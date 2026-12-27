"""L'interieur du manoir, d'apres les six images de reference : hall a double volee, salon, cuisine, salle a manger, suite violette, cabinet des cartes.
Axe a a=0 ; corps central a -21..21, b 15..25, ailes |a| 15..25, b 1..21 ; planchers a y=0 et y=5, plafond a y=10."""
from interieurs import *
ET, DAL, PARQ, FO = "o:etoffe_violette", "o:dallage_clair", "o:parquet", "dark_oak_fence"; DK = "dark_oak_planks"
COTE = {"north": (1, 0), "south": (1, 0), "east": (0, 1), "west": (0, 1)}
def canape(p, y, a, b, f, n=3):
    """a, b : le bout de plus petites coordonnees."""
    dx, dz = COTE[f]
    for i in range(n): k = "m" if 0 < i < n-1 else ("a" if (i == 0) == (f in ("north", "east")) else "b"); p.set(a+dx*i, y, b+dz*i, m("canape_manoir_"+k, f))
def tapis_b(p, y, a0, b0, a1, b1, c=("violet", "creme", "violet")):
    """Un tapis a cadres : bord, filet, fond."""
    for a in range(a0, a1+1):
        for b in range(b0, b1+1): 
            k = c[min(2, a-a0, a1-a, b-b0, b1-b)]
            if p.get(a, y, b) <= 1: p.set(a, y, b, m("tapis_"+k))
            elif y == 1: p.set(a, 0, b, "o:etoffe_"+{"violet": "violette"}.get(k, k))  # sous les pieds des meubles
def rideaux(p, y, murs):
    """murs : (facade du mur ou est la fenetre, case devant la fenetre) ; le rideau tombe des deux cotes."""
    for f, a, b in murs:
        dx, dz = COTE[f]
        for s in (-1, 1):
            p.libre(a+dx*s, y+2, b+dz*s, m("rideau_violet_haut", f))
            for k in (1, 0): p.libre(a+dx*s, y+k, b+dz*s, m("rideau_violet", f))
def poutres(p, y, a0, a1, b0, b1, pas=4, mat=DK): [p.libre(a, y, b, dal(mat, True)) for a in range(a0, a1+1, pas) for b in range(b0, b1+1)]
def mur_livres(p, y, cases, f, h=4): [p.libre(a, y+k, b, "bookshelf" if (a+b+k) % 3 == 0 else m("etagere_livres", f)) for a, b in cases for k in range(h)]
def pose(p, y, a, b, e, dessus=None): p.set(a, y, b, e); dessus and p.set(a, y+1, b, dessus)
def arcade(p, y, a0, a1, b, h=3):
    """Une baie dans une cloison b, au cintre de pierre."""
    p.box(a0, y, b, a1, y+h-1, b, "air"); p.set(a0, y+h-1, b, esc(LIS, "west", True)); p.set(a1, y+h-1, b, esc(LIS, "east", True))
def interieur(p):
    LA = "lantern[hanging=false]"; LP = "lantern[hanging=true]"; BO = "candle[candles=4,lit=true]"; VL = m("vase_lilas")
    # ---- le gros oeuvre
    for y in (1, 6):
        p.box(-21, y, 15, 21, y+3, 25, "air"); p.box(-3, y, 12, 3, y+3, 14, "air")
        for s in (-1, 1): a0, a1 = sorted((15*s, 25*s)); p.box(a0, y, 1, a1, y+3, 21, "air")
    for s in (-1, 1):
        a0, a1 = sorted((15*s, 25*s)); c0, c1 = sorted((10*s, 21*s))
        for y, sol in ((0, PARQ if s < 0 else DAL), (5, PARQ)): p.box(a0, y, 1, a1, y, 21, sol); p.box(c0, y, 15, c1, y, 25, sol)
        p.box(a0, 10, 15, a1, 10, 21, DK); p.box(c0, 10, 15, c1, 10, 25, DK); p.box(9*s, 0, 15, 9*s, 10, 25, LIS); [p.box(a0, y, 14, a1, y+3, 14, LIS) for y in (1, 6)]
        for y in (1, 6):  # les baies du hall
            p.box(9*s, y, 17, 9*s, y+2, 18, "air"); p.set(9*s, y+2, 17, esc(LIS, "north", True)); p.set(9*s, y+2, 18, esc(LIS, "south", True))
    p.box(-8, 0, 12, 8, 0, 25, DAL); p.box(-3, 0, 12, 3, 0, 14, DAL); p.box(-8, 5, 15, 8, 5, 25, DAL); p.box(-3, 5, 12, 3, 5, 14, DAL); p.box(-8, 10, 15, 8, 10, 25, DK); p.box(-4, 5, 17, 4, 5, 25, "air")
    # ---- 1. le hall : une volee, un palier devant la grande baie, deux volees vers les galeries
    for i in (1, 2, 3):
        b = 18+i; p.box(-1, 1, b, 1, i, b, LIS); p.box(-1, i, b, 1, i, b, esc(ET, "south"))
        for a in (-2, 2): p.box(a, 1, b, a, i, b, LIS); p.set(a, i+1, b, FO)
    for a in (-2, 2): p.set(a, 1, 18, LIS); p.set(a, 2, 18, LA)
    p.box(-3, 1, 22, 3, 3, 25, LIS); p.box(-1, 3, 22, 1, 3, 24, ET); [p.box(-3, 3, b, 3, 3, b, ET) for b in (24,)]; [p.set(a, 4, 22, FO) for a in (-2, 2)]
    for s, f in ((-1, "west"), (1, "east")):
        p.set(3*s, 4, 22, LIS); p.set(3*s, 5, 22, FO); p.set(4*s, 4, 22, esc(LIS, f, True)); p.set(4*s, 5, 22, LIS); p.set(4*s, 6, 22, FO); p.set(5*s, 6, 22, LIS); p.set(5*s, 7, 22, LA)
        for b in (23, 24, 25): q = ET if b == 24 else LIS; p.set(3*s, 4, b, esc(q, f)); p.set(4*s, 4, b, esc(LIS, f, True)); p.set(4*s, 5, b, esc(q, f))
        p.box(5*s, 6, 17, 5*s, 6, 21, FO)
        for y in (1, 6): p.box(5*s, y, 16, 5*s, y+3, 16, LIS); y == 1 and (p.set(5*s, 1, 16, CAL), p.box(5*s, 1, 21, 5*s, 4, 21, LIS), p.set(5*s, 1, 21, CAL)); [p.set(5*s-s*k, y+3, 16, esc(LIS, "east" if s*k > 0 else "west", True)) for k in (-1,)]
        p.set(5*s, 4, 15, esc(LIS, "south", True)); p.set(5*s, 9, 15, esc(LIS, "south", True)); p.set(6*s, 4, 21, esc(LIS, "west" if s > 0 else "east", True))
        w = "west" if s > 0 else "east"; p.set(5*s, 3, 15, m("applique")); p.set(5*s, 3, 20, m("applique")); p.set(4*s, 3, 16, m("applique", w)); p.set(4*s, 8, 16, m("applique", w)); p.set(5*s, 8, 17, m("applique", "south"))
        for b, e in ((21, VL), (22, LA), (23, VL)): pose(p, 1, 8*s, b, m("commode", w), e)  # la console de l'entree, sous la galerie
        p.set(8*s, 3, 21, m("tableau_paysage", w)); p.set(8*s, 3, 23, m("tableau_marine", w)); p.set(8*s, 3, 15, m("applique", w)); p.set(8*s, 3, 20, m("applique", w)); pose(p, 1, 6*s, 25, m("arbuste_manoir")); p.set(8*s, 1, 15, m("arbuste_manoir")); p.set(8*s, 1, 25, m("arbuste_manoir"))
        for b in (21, 22, 23): p.set(8*s, 6, b, m("commode", w)) if b != 22 else p.set(8*s, 6, b, m("banc_manoir", w))
        p.set(8*s, 7, 21, VL); p.set(8*s, 7, 23, LA); p.set(8*s, 8, 22, m("tableau_bouquet", w)); p.set(8*s, 8, 20, m("applique", w)); p.set(8*s, 8, 15, m("applique", w)); p.set(8*s, 6, 25, m("arbuste_manoir")); p.set(6*s, 8, 25, m("applique")); p.set(3*s, 9, 25, m("tenture_rosace")); p.set(6*s, 3, 25, m("applique"))
        p.set(7*s, 4, 19, LP); p.set(7*s, 9, 19, LP); rideaux(p, 7, [("north", 8*s, 25)])
        tapis_b(p, 6, *sorted((6*s, 7*s))[:1], 16, sorted((6*s, 7*s))[1], 24, ("violet",)*3)
    p.box(-4, 6, 16, 4, 6, 16, FO); p.box(-2, 5, 26, 2, 9, 26, "o:fenetre[facing=south]"); p.box(0, 1, 26, 0, 4, 26, "o:crepi_blanc"); p.box(-1, 1, 27, 1, 9, 27, "air"); p.box(-2, 5, 27, 2, 9, 27, "air"); p.box(-2, 4, 27, 2, 4, 27, "o:jardiniere_violette[facing=south]"); p.box(0, 1, 26, 0, 1, 26, CAL)
    [p.set(a, 4, 25, LA) for a in (-2, 2)]; p.set(0, 9, 18, "chain[axis=y]"); p.set(0, 8, 18, m("grand_lustre")); p.set(0, 9, 13, LP); p.set(0, 4, 13, LP); p.set(0, 4, 15, LP)
    for a in range(-3, 4):
        for b in range(12, 18): p.libre(a, 1, b, m("tapis_"+("creme" if abs(a) == 2 else "violet")))
    for a in (-3, 3): p.set(a, 1, 14, "air") if 0 else None; p.set(a, 6, 12, m("arbuste_manoir")); p.set(a, 6, 14, m("fauteuil_manoir", "west" if a > 0 else "east")); p.set(a, 8, 13, m("applique", "west" if a > 0 else "east"))
    tapis_b(p, 6, -2, 12, 2, 14, ("violet", "creme", "creme"))
    # ---- 2. le salon (rez-de-chaussee, a gauche)
    p.box(-20, 1, 15, -16, 3, 15, LIS); p.box(-20, 1, 15, -20, 1, 15, CAL); p.set(-16, 1, 15, CAL); p.box(-19, 1, 14, -17, 2, 14, "polished_blackstone_bricks"); p.box(-19, 1, 15, -17, 1, 15, "campfire[lit=true,facing=south]"); p.box(-19, 2, 15, -17, 2, 15, "air"); p.set(-19, 2, 15, esc(LIS, "west", True)); p.set(-17, 2, 15, esc(LIS, "east", True))
    p.box(-20, 3, 16, -16, 3, 16, dal(LIS, True)); [p.set(-19+i, 4, 15, m(f"tableau_manoir_0{i}", "south")) for i in range(3)]; p.set(-20, 4, 15, m("vase_lilas")); p.set(-16, 4, 15, BO)
    mur_livres(p, 1, ((-21, 15), (-15, 15), (-14, 15), (-13, 15)), "south"); canape(p, 1, -21, 18, "east"); canape(p, 1, -15, 18, "west"); [pose(p, 1, -18, b, m("table_basse"), e) for b, e in ((18, m("livre_ouvert")), (19, VL), (20, None))]; tapis_b(p, 1, -20, 17, -16, 21)
    [pose(p, 1, a, 21, m("chevet", "south" if 0 else "north"), LA) for a in (-21, -15)]; p.set(-18, 1, 23, m("banc_manoir")); p.set(-17, 1, 23, m("banc_manoir")); p.set(-19, 1, 23, m("banc_manoir"))
    pose(p, 1, -12, 22, "o:table_bois", m("vase_lilas")); p.set(-13, 1, 22, m("chaise_manoir", "east")); p.set(-11, 1, 22, m("chaise_manoir", "west")); pose(p, 1, -25, 17, m("fauteuil_manoir", "east")); pose(p, 1, -25, 16, m("chevet", "east"), LA); p.set(-24, 1, 17, m("pouf_violet")); [p.set(a, 1, b, m("arbuste_manoir")) for a, b in ((-25, 21), (-21, 25), (-10, 25), (-10, 15))]
    [pose(p, 1, a, 25, m("commode"), e) for a, e in ((-14, VL), (-18, LA), (-13, BO), (-19, m("pile_livres")))]
    # ---- la bibliotheque (aile gauche, devant)
    arcade(p, 1, -24, -23, 14); mur_livres(p, 1, [(a, b) for a in (-25,) for b in (1, 5, 9, 13)]+[(-25, 2), (-25, 4), (-25, 8), (-25, 10), (-25, 12), (-25, 6)], "east"); mur_livres(p, 1, [(-15, b) for b in (1, 2, 4, 5, 6, 8, 9, 10, 12, 13)], "west"); mur_livres(p, 1, [(a, 13) for a in (-21, -20, -19, -18, -17, -16)], "north"); mur_livres(p, 1, [(a, 1) for a in (-24, -21, -20, -19, -16)], "south")
    [mur_livres(p, 1, [(a, 10)], "north", 2) for a in (-21, -20, -19, -18)]; [p.set(a, 3, 10, e) for a, e in ((-21, LA), (-19, m("globe")), (-18, VL))]
    [pose(p, 1, a, 5, m("grande_table", "south"), e) for a, e in ((-21, m("pile_livres")), (-20, LA), (-19, m("livre_ouvert")))]; [p.set(a, 1, b, m("chaise_manoir", f)) for a in (-21, -19) for b, f in ((4, "south"), (6, "north"))]; tapis_b(p, 1, -23, 3, -17, 7); p.set(-17, 1, 2, m("fauteuil_manoir", "south")) if 0 else None
    pose(p, 1, -22, 9, m("fauteuil_manoir", "north")) ; pose(p, 1, -17, 9, m("fauteuil_manoir", "north")); p.set(-24, 1, 1, "bookshelf")
    # ---- 4. la salle a manger (rez-de-chaussee, a droite)
    for i, a in enumerate(range(12, 21)):
        d = {0: None, 1: m("assiettes"), 2: BO, 3: m("assiettes"), 4: VL, 5: m("assiettes"), 6: BO, 7: m("assiettes"), 8: None}[i]
        pose(p, 1, a, 19, m("grande_table", "north"), d); pose(p, 1, a, 20, m("grande_table", "south"), d if i in (1, 3, 5, 7) else None)
        if i % 2 == 0: p.set(a, 1, 18, m("chaise_manoir", "south")); p.set(a, 1, 21, m("chaise_manoir", "north"))
    p.set(11, 1, 19, m("chaise_manoir", "east")); p.set(21, 1, 20, m("chaise_manoir", "west")); p.set(14, 4, 19, m("grand_lustre")); p.set(18, 4, 19, m("grand_lustre"))
    tapis_b(p, 1, 10, 17, 22, 22, ("creme", "lilas", "creme"))
    [pose(p, 1, a, 15, m("commode", "south"), e) for a, e in ((16, VL), (17, LA), (18, m("assiettes")), (19, VL))]; [p.set(17+j, 4-i, 15, m(f"grande_rosace_{i}{j}", "south")) for i in (0, 1) for j in (0, 1)]; [p.set(a, 3, 15, m("applique", "south")) for a in (15, 20)]
    [p.set(a, 1, b, m("arbuste_manoir")) for a, b in ((10, 15), (10, 25), (21, 15), (25, 21), (21, 25), (14, 15))]; [pose(p, 1, a, 25, m("commode"), e) for a, e in ((13, m("chopes")), (14, VL), (15, m("assiettes")), (18, LA), (17, m("plateau_pain")))]
    # ---- 3. la cuisine et son garde-manger (aile droite, devant)
    arcade(p, 1, 22, 23, 14); p.box(15, 1, 4, 25, 4, 4, LIS); arcade(p, 1, 18, 21, 4, 4)
    B_ = "stone_bricks"; p.box(25, 1, 8, 25, 4, 10, B_); p.set(25, 1, 9, "campfire[lit=true,facing=west]"); p.set(25, 2, 9, "air"); p.box(24, 3, 8, 24, 3, 10, esc(B_, "east", True)); p.box(24, 4, 8, 24, 4, 10, esc(B_, "east")); p.set(24, 4, 9, B_)
    for b, e, d in ((5, m("plan_travail", "west"), m("plateau_pain")), (6, m("plan_travail", "west"), None), (7, m("evier", "west"), None), (11, m("plan_travail", "west"), "o:seau"), (12, "smoker[facing=west,lit=true]", None), (13, "furnace[facing=west,lit=true]", None)): pose(p, 1, 25, b, e, d)
    [p.set(25, 3, b, m("etagere_pots", "west")) for b in (5, 13)]; p.set(25, 4, 5, m("suspension", "west"))
    for i, b in enumerate(range(7, 11)): k = ("ilot_bout_", "ilot", "ilot", "ilot_bout_"); p.set(21, 1, b, m(k[i]+(("d" if i == 0 else "g") if k[i][-1] == "_" else ""), "east")); p.set(20, 1, b, m(k[i]+(("g" if i == 0 else "d") if k[i][-1] == "_" else ""), "west")); p.set(19, 1, b, m("tabouret_manoir", "west"))
    p.set(21, 2, 7, LA); p.set(20, 2, 8, VL); p.set(21, 2, 9, m("coupe_fruits", "west")); p.set(20, 2, 10, m("plateau_pain", "east"))
    p.set(20, 4, 7, LP); p.set(20, 4, 8, m("casseroles")); p.set(20, 4, 9, m("casseroles")); p.set(20, 4, 10, LP); tapis_b(p, 1, 16, 6, 18, 11, ("violet", "creme", "violet"))
    for b, e, d in ((5, m("commode", "east"), VL), (6, m("plan_travail", "east"), m("balance", "east")), (8, m("plan_travail", "east"), m("assiettes")), (9, m("plan_travail", "east"), m("panier_ble")), (10, m("commode", "east"), LA), (12, "barrel[facing=up]", m("coupe_fruits")), (13, "o:sac", None)): pose(p, 1, 15, b, e, d)
    [p.set(15, 3, b, m(e, "east")) for b, e in ((5, "etagere_pots"), (6, "herbes"), (8, "herbes"), (9, "etagere_pots"), (10, "herbes"), (13, "etagere_fruits"))]; p.set(17, 3, 13, m("tableau_bouquet")); [p.set(a, 3, 5, m("applique", "south")) for a in (17, 22)]; p.set(20, 3, 13, m("applique")); p.set(18, 1, 13, m("arbuste_manoir"))
    for a, k in ((15, "pain"), (16, "fruits"), (18, "pots"), (19, "pain"), (20, "potions"), (21, "fruits"), (22, "pots"), (24, "pain"), (25, "pots")): p.set(a, 1, 1, "barrel[facing=south]" if a % 2 else "o:caisse"); [p.set(a, y, 1, m("etagere_"+k, "south")) for y in (2, 3)]
    pose(p, 1, 17, 1, "o:sac"); pose(p, 1, 23, 1, m("panier_ble")); pose(p, 1, 15, 2, "o:caisse_pomme"); pose(p, 1, 25, 2, "barrel[facing=up]", m("coupe_fruits")); pose(p, 1, 24, 3, "o:sac"); pose(p, 1, 16, 3, "o:caisse_legume"); p.set(20, 4, 2, LP); p.set(16, 4, 2, LP); p.set(24, 4, 2, LP)
    # ---- 5. la suite (etage, a gauche) : lit a baldaquin, balcon, dressing et bain
    [lit(p, a, 6, 16, "north", "purple") for a in (-19, -18)]; [p.box(a, 6, 17, a, 8, 17, LIS) for a in (-20, -17)]; p.box(-20, 9, 15, -17, 9, 17, DK); p.box(-20, 9, 18, -17, 9, 18, dal(DK, True)); [p.set(a, 8, 17, m("rideau_violet_haut")) if 0 else p.set(a, 8, 17, "o:toile_blanche_dalle[type=top]") for a in (-19, -18)]
    [(p.set(a, y, b, m("rideau_violet" + ("_haut" if y == 8 else ""), f))) for a, f in ((-20, "east"), (-17, "west")) for b in (15, 16) for y in (6, 7, 8)]; [p.set(-19+j, 8-i, 15, m(f"grande_rosace_{i}{j}", "south")) for i in (0, 1) for j in (0, 1)]
    [pose(p, 6, a, 15, m("commode", "south"), e) for a, e in ((-21, LA), (-22, VL), (-16, LA), (-15, VL))]; [p.set(a, 6, 18, m("banc_manoir")) for a in (-19, -18)]; tapis_b(p, 6, -22, 16, -15, 21, ("lilas", "creme", "violet"))
    [p.set(a, 8, b, m("applique", f)) for a, b, f in ((-21, 15, "south"), (-16, 15, "south"), (-10, 21, "west"), (-10, 16, "west"))]
    canape(p, 6, -13, 15, "south"); pose(p, 6, -10, 23, m("coiffeuse", "west")); p.set(-11, 6, 23, m("pouf_violet")); [p.set(a, 6, b, m("arbuste_manoir")) for a, b in ((-10, 25), (-14, 25), (-18, 25), (-25, 21))]; [pose(p, 6, a, 25, m("commode"), e) for a, e in ((-13, m("pile_livres")), (-21, VL))]; pose(p, 6, -25, 17, m("fauteuil_manoir", "east")); pose(p, 6, -25, 16, m("chevet", "east"), m("pile_livres")); p.set(-11, 8, 15, m("tableau_paysage", "south"))
    # la porte-fenetre et le balcon, sur le jardin
    p.box(-19, 6, 27, -13, 8, 27, "air"); p.box(-17, 6, 26, -15, 8, 26, "o:fenetre[facing=south]"); p.box(-16, 6, 26, -16, 8, 26, "air"); p.box(-18, 5, 27, -14, 5, 29, LIS); p.box(-18, 4, 27, -14, 4, 27, "air"); [p.set(a, 4, 27, esc(LIS, "north", True)) for a in (-18, -14)]; [p.set(a, 4, 28, esc(LIS, "north", True)) for a in (-18, -14)]
    p.box(-18, 6, 29, -14, 6, 29, FO); [p.box(a, 6, 27, a, 6, 28, FO) for a in (-18, -14)]; [(p.set(a, 6, 29, LIS), p.set(a, 7, 29, LA)) for a in (-18, -14)]; p.set(-17, 6, 28, m("vase_lilas")); p.set(-15, 6, 28, m("chaise_manoir", "west"))
    arcade(p, 6, -24, -23, 14); p.box(-25, 6, 7, -15, 9, 7, LIS); p.box(-25, 6, 7, -25, 9, 7, LIS); arcade(p, 6, -21, -19, 7); [p.set(a, 6, 13, m("penderie")) for a in (-21, -20, -19, -18, -17)]; [p.set(-15, 6, b, m("penderie", "west")) for b in (8, 9, 12, 13)]; p.set(-15, 6, 10, m("commode", "west")); p.set(-15, 7, 10, VL)
    [pose(p, 6, -25, b, e, d) for b, e, d in ((8, m("commode", "east"), m("pile_linge")), (9, m("coiffeuse", "east"), None), (10, m("commode", "east"), LA), (13, m("arbuste_manoir"), None))]; p.set(-24, 6, 9, m("pouf_violet")); p.set(-20, 6, 10, m("banc_manoir")); p.set(-19, 6, 10, m("banc_manoir")); tapis_b(p, 6, -22, 9, -17, 11, ("violet", "creme", "creme"))
    p.box(-25, 5, 1, -15, 5, 6, DAL); p.box(-22, 6, 2, -18, 6, 4, "smooth_quartz"); p.box(-21, 6, 3, -19, 6, 3, "water[level=0]"); p.box(-22, 6, 5, -18, 6, 5, esc("smooth_quartz", "north")); [p.set(a, 7, 2, e) for a, e in ((-22, VL), (-21, BO), (-18, LA), (-19, m("pile_linge")))]
    [pose(p, 6, a, b, e, d) for a, b, e, d in ((-25, 5, m("evier", "east"), None), (-25, 4, m("plan_travail", "east"), VL), (-15, 5, m("commode", "west"), m("pile_linge")), (-15, 1, m("arbuste_manoir"), None), (-25, 1, m("arbuste_manoir"), None))]
    # ---- 6. le cabinet des cartes (etage, a droite)
    [p.set(16+j, 9-i, 15, m(f"carte_monde_{i}{j}", "south")) for i in range(3) for j in range(5)]; [pose(p, 6, a, 15, m("commode", "south")) for a in (16, 17, 18, 19, 20)]; mur_livres(p, 6, ((15, 15), (14, 15), (21, 15), (13, 15)), "south"); mur_livres(p, 6, [(a, 25) for a in (10, 14, 18, 21)], "north"); mur_livres(p, 6, ((10, 20), (10, 21), (10, 22), (10, 23), (10, 24)), "west" if 0 else "east")
    pose(p, 6, 17, 19, m("bureau", "north"), LA); pose(p, 6, 18, 19, m("bureau", "north"), m("livre_ouvert", "south")); pose(p, 6, 19, 19, m("bureau", "north"), m("carte_posee")); p.set(18, 6, 18, m("chaise_manoir", "south")); tapis_b(p, 6, 14, 17, 21, 22, ("creme", "lilas", "creme"))
    p.set(24, 6, 17, m("sphere_armillaire")); p.set(24, 6, 20, m("telescope", "west" if 0 else "west")); pose(p, 6, 13, 21, m("fauteuil_manoir", "east")); p.set(14, 6, 21, m("pouf_violet")); pose(p, 6, 13, 20, m("chevet", "east"), LA); [pose(p, 6, a, 23, "o:table_bois", m("carte_posee", f)) for a, f in ((16, "north"), (17, "south"))]; p.set(18, 6, 23, m("chaise_manoir", "west"))
    [p.set(a, 6, b, m("arbuste_manoir")) for a, b in ((25, 21), (25, 15), (10, 15), (12, 25))]; [pose(p, 6, a, 25, m("commode"), e) for a, e in ((11, m("globe")), (13, m("pile_livres")), (15, VL), (17, LA), (19, m("pile_livres")))]; [p.set(a, 8, 16, "air") for a in range(16, 21)]
    # la chambre d'amis (aile droite, devant)
    arcade(p, 6, 22, 23, 14)
    for a in (18, 21): lit(p, a, 6, 2, "north", "purple"); p.set(a, 6, 3, m("banc_manoir"))
    [pose(p, 6, a, 1, m("chevet", "south"), e) for a, e in ((17, LA), (19, VL), (20, m("pile_livres")), (22, LA))]; [p.set(a, 9, 1, m("tenture_rosace", "south")) for a in (19, 20)]; tapis_b(p, 6, 16, 4, 23, 8); [p.set(15, 6, b, m("penderie", "east")) for b in (9, 10)]; canape(p, 6, 17, 13, "north"); pose(p, 6, 18, 11, m("table_basse"), VL); tapis_b(p, 6, 16, 10, 20, 12, ("lilas", "creme", "creme"))
    pose(p, 6, 25, 9, m("bureau", "west"), LA); pose(p, 6, 25, 10, m("bureau", "west"), m("livre_ouvert", "west")); p.set(24, 6, 9, m("chaise_manoir", "east")); pose(p, 6, 25, 5, m("coiffeuse", "west")); [p.set(a, 6, b, m("arbuste_manoir")) for a, b in ((15, 1), (25, 1), (25, 13), (15, 13))]
    # ---- poutres, rideaux, appliques et lanternes
    for y in (4, 9):
        for s in (-1, 1): a0, a1 = sorted((11*s, 25*s)); poutres(p, y, a0, a1, 15, 25); a0, a1 = sorted((16*s, 24*s)); poutres(p, y, a0, a1, 1, 13)
    for y in (1, 6):
        F_ = [("north", a, 25) for a in (-20, -16, -12, 12, 16, 20) if not (y == 6 and a == -16)]+[("east", -25, b) for b in (15, 19, 3, 7, 11)]+[("west", 25, b) for b in (15, 19, 3, 7, 11)]+[("west", -15, b) for b in (3, 7, 11)]+[("east", 15, b) for b in (3, 7, 11)]+[("south", a, 1) for a in (-23, -17, 17, 23)]+[("south", a, 15) for a in (-11, 11)]
        rideaux(p, y+0, [q for q in F_ if not (y == 1 and q[0] in ("east", "west", "south") and q[1] > 14 and q[2] < 14) and not (q[2] == 7 and y == 6 and q[1] < 0)])
    if 1: p.set(-19, 8, 25, m("rideau_violet_haut")); [p.set(a, k, 25, m("rideau_violet"+("_haut" if k == 8 else ""))) for a in (-18, -14) for k in (8,)]
    for y in (0, 5):
        for s in (-1, 1):
            c = {(a*s, b) for a in range(10, 22) for b in range(15, 26)} | {(a*s, b) for a in range(22, 26) for b in range(15, 22)}; e = {(a*s, b) for a in range(15, 26) for b in range(1, 14)}
            for z, n in ((c, 5), (e, 4)): t = Etage(p, y, z); [t.paroi(3, m("applique")) for _ in range(n)]; t.haut = 3; [p.set(a, y+4, b, LP) for a, b in ((12*s, 17), (24*s, 18), (13*s, 23), (20*s, 23), (17*s, 9), (22*s, 5), (22*s, 11), (17*s, 3)) if p.get(a, y+4, b) <= 1 and p.get(a, y+5, b) > 1]
