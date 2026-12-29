"""Les monuments d'Elyshimasi, d'apres l'image aux huit vues : le pont aux deux tours, le palais, l'observatoire, le theatre ; et ceux du port : la capitainerie, le phare, les bateaux, le chantier."""
from maisons import *
CU, OR = "waxed_cut_copper", "gold_block"
def terre_(x, z): i, k = I(x, z); return int(H[i, k])
def spirale(p, a0, b0, y0, y1, n=6, m="spruce_planks"):
    """Un escalier tournant contre les murs d'une tour de n x n cases vides ; il monte de y0 jusqu'au plancher y1."""
    s = n-1; T_4 = [(a0+i, b0) for i in range(s)]+[(a0+s, b0+i) for i in range(s)]+[(a0+s-i, b0+s) for i in range(s)]+[(a0, b0+s-i) for i in range(s)]; y, k = y0, 0
    while y <= y1:
        a, b = T_4[k % len(T_4)]; coin = k % s == 0; f = ("east", "south", "west", "north")[(k % len(T_4))//s]
        if k:
            if coin: p.set(a, y-1, b, m)
            else: p.set(a, y, b, esc(m, f)); y += 1
            p.box(a, y+(0 if not coin else 0), b, a, y+2, b, "air")
        k += 1
    for a in (a0+1, a0+s-1):
        for b in (b0+1, b0+s-1): 0 and p.set(a, y0, b, "air")
def tour_(p, a0, b0, a1, b1, h, toit=True, fen=(3,), ban=None, frise=None):
    """Une grande tour creme : pilastres, corniches, baies en haut, toit a quatre pans releve."""
    p.sol(a0, b0, a1, b1, None, RG); p.box(a0, 1, b0, a1, h, b1, PC); p.box(a0+1, 1, b0+1, a1-1, h-1, b1-1, "air"); p.box(a0, 0, b0, a1, 0, b1, PD); p.murs(a0, 1, b0, a1, 1, b1, RG)
    for q, L in murs4(p, a0, b0, a1, b1):
        [pilastre(q, a, 1, h-1) for a in (0, L-1)]; corniche(q, -1, L, h-6); corniche(q, -1, L, h); q.box(1, h, 0, L-2, h, 0, frise or FT); c = L//2; [q.box(c-1-(L % 2 == 0)*0, h-5, 0, c+(1 if L % 2 else 0), h-3, 0, CRO)]; q.box(c-2, h-2, -1, c+1+(L % 2), h-2, -1, esc(MO, "south", True)); [fenetre(q, c-(L % 2 == 0), y, 1+(L % 2 == 0), 3, bac=y > 6) for y in fen]; ban and banniere(q, 2 if L < 9 else c, ban); [q.libre(a, h-7, -1, N_("console_pierre")) for a in (1, L-2)]
    toit and croupe(p, a0, b0, a1, b1, h+1, 2 if a1-a0 > 6 else 1)
def descend(q, a0, a1, y=0, m=None, b=0):
    """Prolonge un mur jusqu'au terrain."""
    for a in range(a0, a1+1):
        x, z = q.at(a, b); i, k = x-X0, z-Z0; h = int(H[i, k]) if WL[i, k] == 0 else int(H[i, k])
        for j in range(y, max(h-q.y, -40), -1): q.set(a, j, b, m or (RG, RG, RM, "o:falaise_claire")[int(rnd[i, k]*97+j*7) % 4])
# ------------------------------------------------------------------ 1. le pont aux deux tours
def pont_aux_tours(x=484, zn=-48, zs=4, y=118):
    """Le pont va du nord au sud ; deux tours de 9 x 9, une grande arche sur le ravin, une galerie d'arcs et une promenade tout en haut."""
    p = P(x-4, y, zn)      # a : 0..8 vers l'est, b : vers le sud
    L = zs-zn+1; c0, c1 = 9, L-10     # le tablier entre les tours
    for b0 in (0, L-9):
        tour_(p, 0, b0, 8, b0+8, 21, True, (3, 11), 8); [descend(q, 0, 8, -1, PC) for q, _ in murs4(p, 0, b0, 8, b0+8)]; p.box(1, 9, b0+1, 7, 9, b0+7, "spruce_planks"); spirale(p, 1, b0+1, 1, 10, 7); p.box(4, 9, b0+4, 4, 9, b0+4, "spruce_planks")
        for f in ("north", "south", "east" if b0 else "west"):   # les passages : une arche basse et, vers le pont, une arche haute
            q = F(p, f, 0, b0, 8, b0+8); q.box(3, 1, 0, 5, 3, 0, "air"); q.box(4, 4, 0, 4, 4, 0, "air"); q.set(3, 4, 0, "air"); q.set(5, 4, 0, "air"); q.set(3, 4, 0, esc(PC, "west", True)); q.set(5, 4, 0, esc(PC, "east", True)); q.box(3, 0, 0, 5, 0, 0, PD); [q.box(a, 1, -1, a, 4, -1, PC) for a in (2, 6)]; q.box(2, 5, -1, 6, 5, -1, PC); q.libre(4, 5, -2, N_("clef_voute")); [q.libre(a, 3, -2, LM) for a in (2, 6)]
        q = F(p, "south" if not b0 else "north", 0, b0, 8, b0+8); q.box(3, 10, 0, 5, 12, 0, "air"); q.box(2, 10, 0, 2, 12, 0, PC); q.box(6, 10, 0, 6, 12, 0, PC); q.box(3, 13, 0, 5, 13, 0, PC); p.set(4, 8, b0+4, LPD); p.set(4, 20, b0+4, LPD)
    # la grande arche : 5 blocs de culee de chaque cote, un arc en plein cintre, deux rangs de voussoirs en saillie
    n = c1-c0+1; r = (n-10)/2; cy = -2-r
    for i in range(n):
        u = i+.5-n/2; t = cy+np.sqrt(max(0, r*r-u*u)) if abs(u) < r else -99
        for a in range(1, 8):
            bas = int(np.ceil(t)) if t > -99 else None
            if bas is not None: p.box(a, bas, c0+i, a, 0, c0+i, PC)
            else:
                X_, Z_ = p.at(a, c0+i); g = terre_(X_, Z_)-p.y; p.box(a, max(g+1, -60), c0+i, a, 0, c0+i, PC)
        if bas is not None:
            for a, s in ((0, "west"), (8, "east")): p.box(a, bas, c0+i, a, min(bas+1, -1), c0+i, PC); (abs(u) > r*.7) and p.box(a, bas, c0+i, a, min(bas+3, -1), c0+i, PC)
    for f in ("west", "east"):
        q = F(p, f, 1, c0, 7, c1); corniche(q, 0, n-1, 0); [q.libre(a, -1, -1, N_("console_pierre")) for a in range(1, n, 3)]; descend(q, 0, 4, 0, PC); descend(q, n-5, n-1, 0, PC); [q.libre(n//2+e, -2-(0 if e == 0 else 0), -1, N_("clef_voute")) for e in (0,)]; [pilastre(q, a, -14, -1, 2) for a in (1, n-3)]; verdure(q, 0, n-1, -1, .5, 6, .5, b=-1)
        w = q.sub(0, 0, 0); m_ = arcade(w, n, 6, 5, 2, 1, 1, 0, True)      # la galerie
        w.box(0, 7, 0, n-1, 8, 0, PC); [w.libre(a, 1, 0, RAM) for a in range(n) if w.get(a, 1, 0) <= 1]; verdure(w, 0, n-1, 7, .55, 5, .55, b=-1); [w.set(a, 9, 0, PC) for a in range(n)]
        for a in range(n): w.set(a, 10, 0, PIL if a % 6 == 0 or a == n-1 else RAM); (a % 12 == 0 or a == n-1) and w.set(a, 11, 0, LD)
    p.box(1, 0, c0, 7, 0, c1, PD); [p.box(a, 0, c0, a, 0, c1, PC) for a in (1, 7)]; p.box(2, 1, c0, 6, 7, c1, "air"); p.box(2, 8, c0, 6, 8, c1, DO); p.box(1, 9, c0, 7, 9, c1, PD); [p.set(4, 0, b, "o:mosaique_turquoise") for b in range(c0+2, c1, 4)]; [p.set(4, 7, b, LPD) for b in range(c0+4, c1, 7)]
    [p.libre(a, 1, b, N_("banc_dos" if (b//5) % 2 else "caisse_fleurie", "east" if a == 2 else "west")) for a in (2, 6) for b in range(c0+5, c1-3, 7)]; p.box(1, 10, c0-1, 7, 12, c0-1, "air") if 0 else None
    s = p.rect(1, c0, 7, c1); return p
# ------------------------------------------------------------------ 2. le palais
def coupole(p, a, b, y, r, ouvert=None, lanterne=True):
    """Une coupole de tuiles a nervures de pierre ; ouvert(u, v, h) garde un vide."""
    R_ = int(np.ceil(r))
    for u in range(-R_-1, R_+2):
        for v in range(-R_-1, R_+2):
            for h in range(0, R_+1):
                d = np.sqrt((u*u+v*v)+(h*1.0)**2)
                if r-1.25 < d <= r+.05 and not (ouvert and ouvert(u, v, h)):
                    ner = min(abs(u), abs(v)) < .6 or abs(abs(u)-abs(v)) < .8 and np.hypot(u, v) > 3; p.set(a+u, y+h, b+v, PC if ner and h < R_-1 and 0 else TT)
                elif 0 <= d-r < .75 and h > 0 and not (ouvert and ouvert(u, v, h)): f = ("east" if u < 0 else "west") if abs(u) > abs(v) else ("south" if v < 0 else "north"); p.libre(a+u, y+h, b+v, esc(TT, f)) if np.hypot(u, v) > h*.5 else p.libre(a+u, y+h, b+v, dal(TT))
    if lanterne: p.box(a-1, y+R_, b-1, a+1, y+R_, b+1, MO); p.box(a, y+R_+1, b, a, y+R_+2, b, PC); [p.set(a+i, y+R_+1, b+j, N_("pilier_rampe")) for i in (-1, 1) for j in (-1, 1)]; p.set(a, y+R_+3, b, LD)
def palais(p):
    """a 0..63, la facade a b = 0, le corps central avance de deux blocs. D'apres l'image : fronton, coupole, deux hautes tours, deux ailes, deux pavillons d'angle."""
    p.box(-2, 1, -3, 65, 48, 32, "air"); p.sol(0, 0, 63, 27, None, RG); p.box(0, 0, 0, 63, 0, 27, "o:dallage_clair"); [p.set(a, 0, b, ("o:pave_gris", "o:pave_clair", PD)[(a*7+b*5+a//3) % 3]) for a in list(range(0, 24))+list(range(40, 64)) for b in list(range(19, 28))+[0, 1, 2, 3]]
    # les ailes : a 7..16 et 47..56, deux etages
    for g in (7, 47):
        corps(p, g-1, 4, g+10, 18, 11); n = F(p, "north", g-1, 4, g+10, 18); s = F(p, "south", g-1, 4, g+10, 18); deux_pans(p, g-1, 4, g+10, 18, 11, "x", 1); [chevrons(q, 12, 10) for q in (n, s)]; p.box(g, 6, 5, g+9, 6, 17, "spruce_planks")
        for q in (n, s): [baie(q, a, a+2, 2, 5, clef=False) for a in (2, 7)]; [baie(q, a, a+2, 8, 10, clef=False) for a in (2, 7)]; [pilastre(q, a, 1, 10) for a in (0, 5, 6, 11)]; q.box(0, 6, 0, 11, 6, 0, FG); q.box(0, 11, 0, 11, 11, 0, FT)
        verdure(n, 0, 11, 7, .5, 4, .6)
    # les pavillons d'angle et les hautes tours
    for a in (0, 57): tour_(p, a, 2, a+6, 8, 17, True, (3, 8), None)
    for a in (17, 39): tour_(p, a, 0, a+7, 7, 27, True, (3, 10, 16), 9); spirale(p, a+1, 1, 1, 20, 6); p.box(a+1, 20, 1, a+6, 20, 6, "spruce_planks"); [p.box(a+1+i, 20, 1, a+1+i, 20, 1, "air") for i in range(0)]
    for a in (17, 39): spirale(p, a+1, 1, 1, 21, 6)
    # le corps central : a 24..39, b -2..27
    corps(p, 24, -2, 39, 27, 18); n = F(p, "north", 24, -2, 39, 27); s = F(p, "south", 24, -2, 39, 27); deux_pans(p, 24, -1, 39, 26, 18, "z", 1); gradins_(n, 16, 18); gradins_(s, 16, 18); [n.box(a, 1, -1, a+1, 17, -1, PC) for a in (0, 14)]; [n.box(a, 1, -2, a+1, 14, -2, PC) for a in (0, 14)]; [(n.box(a, 1, -2, a+1, 1, -2, MO), n.box(a, 14, -2, a+1, 14, -2, MO), n.box(a, 15, -2, a+1, 15, -2, esc(PC, "south"))) for a in (0, 14)]
    baie(n, 4, 11, 8, 21, clef=False); [banniere(n, a, 13) for a in (2, 13)]; q = n.sub(0, 0, 0); porte_(q, 7); [q.libre(a, 3, -2, LM) for a in (5, 10)]; q.box(3, 7, -1, 12, 7, -1, MO); [q.libre(a, 8, -1, N_("caisse_fleurie")) for a in range(4, 12)]; baie(s, 4, 11, 8, 18, clef=False); [fenetre(s, a, 3, 2, 3) for a in (2, 12)]
    for f, L in (("west", 30), ("east", 30)): q = F(p, f, 24, -2, 39, 27); d = 20 if f == "west" else 3; [baie(q, a, a+2, 5, 13, clef=False) for a in ((3, 8) if f == "west" else (19, 24))]; chevrons(q, L, 17); q.box(0, 18, 0, L-1, 18, 0, FT)
    # la coupole, sur un tambour ajoure
    for u in range(-8, 9):
        for v in range(-8, 9):
            d = np.hypot(u, v)
            if d < 7.6: p.box(32+u-(1 if 0 else 0), 18, 13+v, 32+u, 26, 13+v, "air" if d < 6.4 else PC); 
            if 6.4 <= d < 7.6 and min(abs(u), abs(v)) <= 1: p.box(32+u, 22, 13+v, 32+u, 25, 13+v, CRO)
            if 7.6 <= d < 8.6: p.libre(32+u, 27, 13+v, dal(MO))
    coupole(p, 32, 13, 27, 7.4)
    # les cheminees, la verdure, les pots
    [cheminee_(p, a, 14, 12, 19) for a in (9, 53)]; [verdure(F(p, "north", a, 0, a+7, 7), 0, 7, 20, .5, 5, .5) for a in (17, 39)]
    for a in list(range(1, 17, 3))+list(range(47, 63, 3)): p.libre(a, 1, 3 if 7 < a < 56 else 1, N_(("caisse_fleurie", "buisson_rose", "trio_amphores")[a % 3]))
    interieur_palais(p)
def interieur_palais(p):
    """La salle du trone sous la coupole, deux salles basses, deux etages d'appartements."""
    p.box(25, 1, -1, 38, 17, 26, "air"); p.box(25, 0, -1, 38, 0, 26, "o:dallage_clair")
    for a in range(25, 39):
        for b in range(-1, 27): k = min(a-25, 38-a); p.set(a, 0, b, "o:mosaique_turquoise" if k == 1 or (a in (31, 32)) else "o:mosaique_creme" if k == 2 and b % 2 else "o:dallage_clair")
    for b in (3, 8, 18, 23):
        for a in (27, 36): p.box(a, 1, b, a, 14, b, COL); [p.set(a, y, b, MO) for y in (1, 14)]; p.box(a, 15, b, a, 17, b, PC); p.set(a+(1 if a < 30 else -1), 9, b, LM.replace("north", "east" if a < 30 else "west")); 
        p.box(25, 17, b, 38, 17, b, f"{POU}[axis=x]")
    for b in range(-1, 22): [p.set(a, 1, b, N_("tapis_"+("creme" if a in (30, 33) else "turquoise"))) for a in (30, 31, 32, 33)]
    # l'estrade et le trone
    p.box(28, 1, 22, 35, 1, 26, PC); p.box(29, 2, 24, 34, 2, 26, PC); p.box(28, 1, 21, 35, 1, 21, esc(PC, "south")); p.box(29, 2, 23, 34, 2, 23, esc(PC, "south")); p.box(30, 3, 26, 33, 9, 26, PC); p.box(31, 3, 26, 32, 8, 26, "o:etoffe_turquoise"); p.set(31, 3, 25, esc(MA, "south")); p.set(32, 3, 25, esc(MA, "south")); [p.box(a, 3, 25, a, 4, 25, OR if 0 else MO) for a in (30, 33)]; [p.set(a, 5, 25, LD) for a in (30, 33)]; [p.box(a, 3, 26, a, 7, 26, PC) for a in (29, 34)]; [(p.set(a, 12, 25, N_("grande_banniere_turquoise")), p.set(a, 10, 25, N_("grande_banniere_bas_turquoise"))) for a in (29, 34)]
    [p.set(a, 2, b, N_(e)) for a, b, e in ((28, 23, "grand_brasero"), (35, 23, "grand_brasero"), (28, 25, "amphore"), (35, 25, "amphore"))]; p.box(32, 18, 13, 32, 24, 13, "chain[axis=y]"); p.set(32, 17, 13, N_("grand_lustre")); [(p.box(32, 16, b, 32, 16, b, "chain[axis=y]"), p.set(32, 15, b, N_("grand_lustre"))) for b in (3, 23)]
    [p.libre(a, 1, b, N_("banc_dos", "east" if a == 25 else "west")) for a in (25, 38) for b in (10, 11, 15, 16)]; [p.libre(a, 1, b, N_(e, "east" if a == 25 else "west")) for a in (25, 38) for b, e in ((9, "vase_cerisier"), (12, "buste"), (14, "buste"), (17, "vase_cerisier"))]
    habiller(p, 25, -1, 38, 26, 1, 8, 5, 5)
    # les passages vers les tours et les ailes
    for a0, a1 in ((23, 24), (39, 40)): p.box(a0-(1 if a0 == 23 else 0), 1, 3, a1+(1 if a0 == 39 else 0), 3, 4, "air")
    for a0, a1 in ((16, 17), (46, 47)): p.box(a0, 1, 5, a1, 3, 6, "air")
    for a in (24, 39): p.box(a, 1, 12, a, 4, 13, "air") if 0 else None
    for g, th, h2 in ((7, RES, 0), (47, LIB, 1)):
        c = {(a, b) for a in range(g, g+10) for b in range(5, 18)}; a_, i_ = (16, 15) if g == 7 else (47, 48); p.box(a_, 1, 5, a_, 3, 6, "air"); p.box(g-1 if g == 7 else g+10, 1, 5, g-1 if g == 7 else g+10, 3, 6, "air"); p.set(a_, 1, 8, "o:ely_door[facing=south,half=lower,hinge=left,open=false]")   # une fausse porte, le temps de placer l'escalier
        meub(p, c, [(6, c)], th, (g, 5, g+9, 17)); p.set(a_, 1, 8, PC)
        p.set(47 if g == 47 else 16, 1, 8, "air") if 0 else None; t0 = 0 if g == 7 else 57; p.box(t0+1, 0, 3, t0+5, 0, 7, "o:mosaique_turquoise"); p.box(t0+(6 if g == 7 else 0), 1, 5, t0+(6 if g == 7 else 0), 3, 6, "air"); p.set(t0+3, 1, 5, N_("fontaine_jet")); [p.libre(t0+a, 1, b, N_(e)) for a, b, e in ((1, 3, "vase_cerisier"), (5, 3, "vase_cerisier"), (1, 7, "amphore"), (5, 7, "buisson_rose"))]; p.box(t0+1, 6, 3, t0+5, 6, 7, "spruce_planks"); p.set(t0+3, 5, 5, LPD)
def parterre_palais(x0=482, z0=40, x1=507, z1=100, y=124, zc=70):
    """Les jardins devant le palais : l'escalier d'honneur au milieu, deux fontaines, deux gloriettes, des haies, l'eau qui passe par-dessus le mur."""
    terrasse(x0, z0, x1, z1, y, ("o:gazon_frais", "o:gazon_frais", "o:mousse_sol"), "nes", 7, "nes"); m = ((np.abs(Z-zc) < 5) & (X >= x0) & (X <= x1)) | ((np.abs(X-495) < 3) & (Z >= z0) & (Z <= z1)) | (np.hypot(X-495, Z-zc) < 9) | ((np.abs(X-489) < 4) & (Z < 46) & (Z >= z0)); m &= (H == y) & (X >= x0) & (X <= x1) & (Z >= z0) & (Z <= z1); pave(m, "o:pave_clair", "o:pave_gris", PD)
    r = np.hypot(X-495, Z-zc); a_ = np.arctan2(Z-zc, X-495); [T.__setitem__(m & q, pid(e)) for q, e in ((np.abs(r-8) < .6, PC), ((r > 4.6) & (r < 6.4+1.2*np.cos(8*a_)), "o:mosaique_turquoise"), ((r > 4.6) & (r < 5.4+.9*np.cos(8*a_)), "o:mosaique_creme"))]; p = P(495, y, zc); [p.set(a, 1, b, MO if max(abs(a), abs(b)) == 2 else "water") for a in range(-2, 3) for b in range(-2, 3)]; p.set(0, 1, 0, PC); p.set(0, 2, 0, N_("grande_statue", "east")); [p.set(a, 2, b, LD) for a in (-2, 2) for b in (-2, 2)]
    for zf in (zc-15, zc+15):   # les bassins et leurs chutes
        for x in range(488, x1+1):
            for z in range(zf-4, zf+5):
                d = np.hypot((x-495), z-zf); can = x >= 499 and abs(z-zf) <= 1; i, k = I(x, z)
                if d <= 4.6 or can or x >= 499 and abs(z-zf) == 2: bord = (d > 3.6 and not can) or x >= 499 and abs(z-zf) == 2 and d > 3.6; V[i, k, y-Y0] = pid(PC if bord else "water"); V[i, k, y+1-Y0] = pid(dal(MO)) if bord else 0; V[i, k, y-1-Y0] = pid("o:mosaique_turquoise"); T[i, k] = pid(PC); USED[i, k] = True
        q = P(495, y, zf); q.box(0, -1, 0, 0, 0, 0, PC); q.set(0, 1, 0, N_("fontaine_etages"))
        for z in range(zf-1, zf+2):
            i, k = I(x1, z); V[i, k, y-Y0] = 2; V[i, k, y+1-Y0:y+4-Y0] = 0; i, k = I(x1+1, z); g = int(H[i, k]); V[i, k, g+1-Y0:y-Y0+1] = pid("water[level=8]"); USED[i, k] = True
            for e in range(2, 5): u, w = I(x1+e, z); V[u, w, int(H[u, w])-Y0] = 2 if abs(int(H[u, w])-g) < 2 else V[u, w, int(H[u, w])-Y0]
    [s_gloriette(P(x, y, z, 1)) for x, z in ((506, z0+2), (506, z1-8))]
    for z in (zc-25, zc-6, zc+6, zc+25): [V.__setitem__((*I(x, z), y+1-Y0), pid("o:haie_ely")) for x in range(499, x1) if V[(*I(x, z), y+1-Y0)] <= 1 and T[I(x, z)] != pid("o:pave_clair")]
    parterre(484, zc-24, 490, zc-19); parterre(484, zc+19, 490, zc+24); arbre_ici("cer_vase", 487, zc-11); arbre_ici("cer_vase", 487, zc+11); arbre_ici("cyp_haut" if 0 else "era_jeune", 503, zc-9); arbre_ici("era_jeune", 503, zc+9)
    [P(499, y, zc+s*k).libre(0, 1, 0, N_("banc_dos", "west")) for s in (-1, 1) for k in (7, 8) if 0]; [P(490, y, zc+k).libre(0, 1, 0, N_("banc_dos", "east")) for k in (-6, -5, 5, 6)]
    # le mur : une file d'arcs en relief
    q = F(P(x0, y, z0), "east", 0, 0, x1-x0, z1-z0); L = z1-z0+1
    for a in range(2, L-6, 8):
        if any(abs((z0+a+4)-zf) < 6 for zf in (zc-15, zc+15)): continue
        d = cintre(6)
        for i in range(8): q.box(a+i, -9, -1, a+i, -1, -1, PC)
        for i in range(6): q.box(a+1+i, -9, -1, a+1+i, -3-d[i], -1, "air"); q.box(a+1+i, -9, 0, a+1+i, -3-d[i], 0, RM if (a+i) % 3 else RG)
        for i in (0, 7): descend(q, a+i, a+i, -9, PC, -1); q.set(a+i, -4, -1, MO)
        q.libre(a+3, -1, -2, N_("clef_voute")); banniere(q, a+3, -5, b=-1) if a % 16 == 2 else None; verdure(q, a, a+7, 0, .5, 5, .5, b=-1)
    verdure(q, 0, L-1, 0, .5, 6, .5, b=-1)
# ------------------------------------------------------------------ 3. l'observatoire
def observatoire(x=436, z=-60, y=140, xt=456, zt=-52, rt=12):
    """La rotonde et sa coupole fendue vers l'est, la grande lunette doree, une aile de lecture, la terrasse ronde portee par des arcs."""
    plat(x-14, z-14, x+12, z+14, y, PAV, RG, 3)
    d = np.hypot(X-xt, Z-zt); m = (d < rt+.5); 
    for i, k in zip(*np.nonzero(m)):   # le disque : plein la ou le terrain porte, sur des arcs ailleurs
        g = int(H[i, k]); dd = d[i, k]
        if g >= y-1 or USED[i, k]: H[i, k] = y; V[i, k] = 0; T[i, k] = pid(PC if dd > rt-1 else "o:pave_clair"); U[i, k] = pid(RG); USED[i, k] = True; continue
        V[i, k, y-1-Y0:y+1-Y0] = (pid(PC), pid(PC if dd > rt-1 else PD if rnd[i, k] < .3 else "o:pave_gris")); USED[i, k] = True
        t = np.degrees(np.arctan2(Z[i, k]-zt, X[i, k]-xt)) % 45
        if dd > rt-2.2:   # la couronne de piliers, deux etages d'arcs
            u = min(t, 45-t)*np.pi/180*rt; c = V[i, k]; pile = u < 1.45
            for haut in (y-2, y-14):
                if haut-6 > g: c[max(g+1, haut-(0 if pile else int(round(3.2*max(0, 1-np.sqrt(max(0, 1-((4.7-u)/3.3)**2))))))-(1 if haut < y-5 else 0))-Y0:haut+1-Y0] = pid(PC)
            if pile: c[g+1-Y0:y-1-Y0] = pid(PC)
        elif dd < 2.5: V[i, k, g+1-Y0:y-1-Y0] = pid(PC)
    q = P(xt, y, zt); r = d; a_ = np.arctan2(Z-zt, X-xt)
    for i, k in zip(*np.nonzero(m)):
        dd = r[i, k]; e = "o:mosaique_turquoise" if 5 < dd < 7+1.3*np.cos(8*a_[i, k]) else "o:mosaique_creme" if abs(dd-9) < .5 or dd < 1.5 else None; e and V.__setitem__((i, k, y-Y0), pid(e)); e and int(H[i, k]) == y and T.__setitem__((i, k), pid(e))
        if dd > rt-.5 and X[i, k] > xt-7: n_ = int(round(np.degrees(a_[i, k])/22.5)); f = abs(np.degrees(a_[i, k])-22.5*n_) < 2.4; V[i, k, y+1-Y0] = pid(PIL if f else N_("rambarde", "north" if abs(Z[i, k]-zt) > abs(X[i, k]-xt) else "east")); f and V.__setitem__((i, k, y+2-Y0), pid(LD))
    # la rotonde
    p = P(x, y, z); r0 = 10
    for u in range(-11, 12):
        for v in range(-11, 12):
            d_ = np.hypot(u, v)
            if d_ < 10.5: i, k = I(x+u, z+v); H[i, k] = y; T[i, k] = pid("o:dallage_clair"); USED[i, k] = True; U[i, k] = pid(RG); p.box(u, 1, v, u, 34, v, "air"); p.set(u, 0, v, "o:mosaique_turquoise" if abs(d_-6) < .6 else "o:mosaique_creme" if d_ < 2 else "o:dallage_clair")
            if 9.4 <= d_ < 10.5: p.box(u, 1, v, u, 10, v, PC); p.set(u, 1, v, RG); p.set(u, 6, v, FG); p.set(u, 10, v, FT)
            if d_ < 9.4: p.set(u, 9, v, "spruce_planks")
            if 10.5 <= d_ < 11.4: [p.libre(u, yy, v, dal(MO, yy != 1)) for yy in (6, 10)]
    for t in range(0, 360, 45):   # les pilastres et les baies
        c, s = np.cos(np.radians(t+22.5)), np.sin(np.radians(t+22.5)); a, b = int(round(c*10.6)), int(round(s*10.6)); p.box(a, 1, b, a, 10, b, PC); p.set(a, 1, b, MO); p.set(a, 11, b, PIL); p.set(a, 12, b, LD)
    for q in (P(x-1, y, z-10), P(x+10, y, z-1, 1), P(x+1, y, z+10, 2), P(x-10, y, z+1, 3)): q.box(0, 2, 0, 2, 4, 0, CRO); q.box(0, 5, 0, 2, 5, 0, PC); q.box(-1, 1, -1, -1, 5, -1, PC); q.box(3, 1, -1, 3, 5, -1, PC); q.box(-1, 5, -1, 3, 5, -1, PC); q.libre(1, 5, -2, N_("clef_voute")); q.libre(-1, 4, -2, LM); q.libre(3, 4, -2, LM)
    e_ = P(x+10, y, z-1, 1); e_.box(0, 1, 0, 2, 4, 0, "air"); e_.box(0, 4, 0, 2, 4, 0, CRO); [e_.set(a, 1+j, 0, f"o:ely_door[facing=south,half={k},hinge={h_},open=false]") for a, h_ in ((0, "left"), (1, "right")) for j, k in ((0, "lower"), (1, "upper"))]; e_.box(2, 1, 0, 2, 3, 0, PC); e_.box(0, 3, 0, 1, 3, 0, CRO); e_.box(0, 4, 0, 2, 4, 0, PC)
    fente = lambda u, v, h: abs(v) <= 2 and u > 0 and h < 9.5 or 0; coupole(p, 0, 0, 10, 10.4, fente)
    for h in range(0, 11):   # l'encadrement de la fente
        for v in (-3, 3): u = int(round(np.sqrt(max(0, 10.4**2-h*h-9)))); [p.set(u+e, 10+h, v, PC) for e in (0, 1)]
    for v in range(-2, 3): p.box(4, 20, v, 5, 20, v, PC); p.set(11, 11, v, RAM.replace("north", "east")) if 0 else p.set(10, 11, v, N_("rambarde", "east"))
    # la lunette : un tube dore qui monte vers l'est, sur son pied tournant
    p.box(-2, 10, -2, 2, 10, 2, "dark_oak_planks"); p.box(0, 11, 0, 0, 12, 0, f"{POU}[axis=y]"); [p.set(a, 11, b, esc(DO, f)) for a, b, f in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south"))]; p.set(0, 11, 1, CU); p.set(0, 12, 1, CU)
    for t in np.arange(-3, 9.6, .25):
        a, h = t*.90, 14+t*.44; g = 1.55 if t > 6 else 1.2 if t > 1 else .75
        for u in (-1, 0, 1):
            for v in (-1, 0, 1):
                for w in (-1, 0, 1):
                    if np.sqrt(u*u*.3+v*v+w*w) <= g and (abs(v)+abs(w) < 2 or t > 6): p.set(int(round(a))+0*u, int(round(h))+w, v, OR if abs(t-6) < .3 or t > 9 or abs(t-1) < .3 else CU)
    p.set(9, 18, 0, "tinted_glass"); p.set(-4, 13, 0, N_("tabouret_turquoise")) if 0 else None
    # l'escalier en colimacon, contre le mur, et le mobilier
    for u in range(-10, 11):
        for v in range(-10, 11):
            d_ = np.hypot(u, v); t = (np.degrees(np.arctan2(v, u))-100) % 360; y_ = np.rint(t*np.pi/180*8*.41*2)/2+.5
            if 6.4 <= d_ < 9.4 and y_ <= 9: h = int(np.ceil(y_)); h > 1 and p.box(u, 1, v, u, h-1, v, "spruce_planks"); p.set(u, h, v, "spruce_slab[type=bottom]" if y_ % 1 else "spruce_planks"); p.box(u, h+1, v, u, max(9, h+3) if h > 5 else h+3, v, "air")
            if 5.4 <= d_ < 6.4 and 90 < t < 150: p.set(u, 10, v, RAM if abs(v) > abs(u) else N_("rambarde", "east"))
    [p.libre(u, 1, v, e) for u, v, e in ((0, 0, N_("sphere_armillaire")), (-3, -5, N_("bureau", "south")), (-2, -5, N_("bureau", "south")), (-3, -4, N_("chaise_turquoise")), (3, -6, N_("globe")), (5, 4, N_("table_nappe", "east")), (6, 4, N_("table_nappe", "east")), (1, -8, N_("etagere_livres", "south")), (2, -8, N_("etagere_livres", "south")), (-1, -8, N_("etagere_livres", "south")), (-4, -7, N_("etagere_livres", "south")), (4, 0, N_("banc_dos", "west")), (0, 3, N_("banc_dos")))]; p.set(5, 2, 4, N_("carte_posee")); p.set(6, 2, 4, N_("livre_ouvert")); [p.libre(u, 2, -8, N_("etagere_livres", "south")) for u in (-1, 1, 2)]; [p.set(u, 8, v, LPD) for u, v in ((4, 4), (-4, -4), (4, -4))]
    [p.libre(u, 10, v, e) for u, v, e in ((-5, 4, N_("bureau")), (-4, 4, N_("bureau")), (-6, -3, N_("commode", "east")), (3, -6, N_("telescope")), (2, 6, N_("globe")))]; p.libre(-5, 11, 4, N_("livre_ouvert")); p.libre(-6, 11, -3, LD)
    # le portique vers la terrasse, l'aile de lecture au nord-ouest
    pose_maison(P(x-24, y, z+16, 0), "basse", LIB) if 0 else None
    return p
# ------------------------------------------------------------------ 4. le theatre
def toit_marches(p, a0, a1, b0, b1, haut, sous=None, plein=False):
    """Un toit fait de marches : haut(a, b) donne la hauteur du dessus ; les bords descendent en escaliers de tuiles, sous() ferme le dessous."""
    h = {(a, b): haut(a, b) for a in range(a0-1, a1+2) for b in range(b0-1, b1+2)}
    for a in range(a0, a1+1):
        for b in range(b0, b1+1):
            y = h[a, b]
            if y is None: continue
            v = lambda i, j: h.get((a+i, b+j)) if h.get((a+i, b+j)) is not None else -99
            e = [f for f, (i, j) in (("south", (0, 1)), ("north", (0, -1)), ("east", (1, 0)), ("west", (-1, 0))) if v(i, j) > y]; bas = [f for f, (i, j) in (("south", (0, -1)), ("north", (0, 1)), ("east", (-1, 0)), ("west", (1, 0))) if v(i, j) < y]
            f = next((q for q in e if q in bas), None) or (bas[0] if bas else None); av = plein and f == "south"; p.set(a, y, b, TT if not f or av and y % 2 else esc(TT, f)); av and y % 2 and p.libre(a, y, b-1, dal(TT, True))   # un rang sur deux deborde sur celui du dessous
            for yy in range(y-1, (sous(a, b) if sous else y-1)-1, -1): p.set(a, yy, b, TT)
def skene(p):
    """La skene, d'apres l'image du theatre : une estrade a degres, deux paires de grosses colonnes carrees sous une dalle, un auvent ondule au-dessus de l'arc,
    un grand toit bas en marches, une lanterne de pierre au sommet, deux tours a corbeaux ; partout des moulures, des pierres en relief, des bannieres. a : -4..32, le milieu est 14."""
    pm = P(*(lambda t: (t[0], p.y, t[1]))(p.at(28, 0)), p.r, True); C2 = (p, pm); r = np.random.default_rng(404); ux = lambda a: abs(a-14)
    p.box(-5, 1, -8, 33, 42, 15, "air"); p.sol(-4, -3, 32, 12, None, RG); p.box(-4, 0, -6, 32, 0, 12, PD)
    for a in range(-4, 33):
        for b in range(-6, 13): x, z = p.at(a, b); USED[x-X0, z-Z0] = True
    # --- l'estrade : dalles roses et creme, degres devant, bacs plantes, lanternes sur piliers
    for a in range(-1, 30):
        for b in range(-5, 0): u = r.random(); p.set(a, 1, b, MO if b == -5 or a in (-1, 29) else "o:mosaique_rose" if u < .12 else "o:pierre_creme" if u < .30 else PD if u < .52 else "o:pave_clair")
    p.box(6, 1, -6, 22, 1, -6, esc(PD, "south"))
    for q in C2:
        q.box(0, 1, -6, 4, 1, -6, "o:gazon_frais"); [q.set(a, 2, -6, N_(e)) for a, e in ((0, "buisson_rose"), (1, "buisson_ely"), (2, "buisson_blanc"), (3, "buisson_rose"), (4, "buisson_ely"))]; [(q.set(a, 1, -6, PC), q.set(a, 2, -6, PIL), q.set(a, 3, -6, LD)) for a in (-1, 5)]; q.box(-1, 1, -7, 5, 1, -7, esc(MO, "south")); [q.libre(a, 1, -7, N_("verdure_a")) for a in ()]
    # --- le corps : murs, salle de scene, coulisses
    p.box(-1, 1, 0, 29, 16, 11, PC); p.box(-1, 1, 0, 29, 1, 11, RG); p.box(6, 3, 1, 22, 11, 10, "air"); p.box(0, 3, 1, 4, 9, 10, "air"); p.box(24, 3, 1, 28, 9, 10, "air"); p.box(0, 2, 1, 28, 2, 10, "o:parquet"); [q.box(5, 3, 4, 5, 5, 6, "air") for q in C2]; p.box(8, 3, 0, 20, 11, 0, "air"); p.box(8, 2, -1, 20, 2, 0, "o:parquet"); p.box(8, 2, -2, 20, 2, -2, esc(PD, "south")); [q.box(7, 2, -2, 7, 2, -1, MO) for q in C2]
    p.box(6, 11, 1, 22, 11, 10, "dark_oak_planks"); [p.box(a, 10, 1, a, 10, 9, f"{POU}[axis=z]") for a in range(6, 23, 4)]; [p.set(a-0, 3+7-l, 10, N_(f"toile_scene_{a-6}_{l}")) for a in range(6, 23) for l in range(8)]
    for q in C2:   # l'interieur chaud : panneaux de papier, poteaux, lanternes
        for b in range(1, 10): q.box(6, 3, b, 6, 9, b, f"{POU}[axis=y]" if b % 3 == 1 else "o:panneau_coulissant[facing=east]" if not 4 <= b <= 6 else "air"); 
        q.box(6, 6, 4, 6, 9, 6, "o:panneau_coulissant[facing=east]"); [q.box(6, 3, b, 6, 9, b, f"{POU}[axis=y]") for b in (3, 7)]; [q.set(a, 9, b, LPD) for a, b in ((8, 4), (8, 8), (12, 6))]
    # --- l'arc en gradins, deux rouleaux
    t = lambda a: 11-(0 if ux(a) <= 2 else 1 if ux(a) == 3 else 2 if ux(a) == 4 else 3 if ux(a) == 5 else 4)
    for a in range(8, 21):
        p.box(a, t(a)+1, -1, a, 13, 0, PC); p.box(a, t(a)+1, -2, a, t(a)+2, -2, PC); ux(a) in (3, 4, 5, 6) and [p.set(a, t(a), b, esc(PC, "west" if a < 14 else "east", True)) for b in (0, -1, -2)]; p.set(a, t(a)+3, -2, esc(MO, "south", True))
    p.libre(14, 12, -3, N_("clef_voute")); [q.box(7, 3, -1, 7, 13, 0, PC) for q in C2]; [q.box(8, 5, -2, 8, 7, -2, "air") for q in C2]; [q.set(8, 6, -2, N_("console_pierre")) for q in C2]
    for q in C2:
        # --- les piles sombres et leur banniere rose
        q.box(5, 2, -1, 7, 11, 0, "dark_oak_planks"); [q.box(a, 2, -1, a, 11, -1, f"{POU}[axis=y]") for a in (5, 7)]; [q.set(5+c+(0 if 1 else 0), 9-l, -2, N_(f"etendard_rose_{c}_{l}")) for c in range(2) for l in range(5)] if 0 else None
        # --- la grosse colonne carree : socle a deux degres, fut a pilastres canneles, chapiteau en corbeaux, dalle epaisse
        for e, y in ((2, 2),): [q.set(a, y, b, esc(PC, f)) for a in range(2-0, 7) for b in range(-6, -1) for f in ("south" if b == -6 else "north" if b == -2 and 0 else "east" if a == 2 else "west" if a == 6 else None,) if f and q.get(a, y, b) <= 1]
        q.box(3, 2, -5, 5, 3, -3, MO); q.box(3, 4, -5, 5, 9, -3, PC); [q.box(a, 4, b, a, 9, b, COL) for a in (3, 5) for b in (-5, -3)]; q.box(4, 5, -5, 4, 8, -5, "o:pierre_spirale")
        for k, y in ((1, 9), (2, 10)): [q.libre(a, y, b, esc(PC, f, True)) for a in range(3-1, 5+2) for b in range(-6, -1) for f in ("south" if b == -6 else "north" if b == -2 else "east" if a == 2 else "west" if a == 6 else None,) if f and k == 1]
        q.box(1, 10, -6, 7, 10, -1, PC); q.box(1, 11, -6, 7, 11, -1, PC); [q.set(a, 11, -7, N_("triglyphe" if (a-1) % 2 == 0 else "metope_fleur")) for a in range(1, 8)]; [q.set(a, 10, -7, N_("denticules")) for a in range(1, 8)] if 0 else None; [q.set(0, 11, b, N_("triglyphe" if b % 2 else "metope_fleur", "west")) for b in range(-6, 0)]; q.box(0, 12, -7, 7, 12, -1, MO); [q.libre(a, 12, -8, esc(MO, "south", True)) for a in range(0, 8)]; [q.libre(-1, 12, b, esc(MO, "east", True)) for b in range(-7, 0)]
        [q.libre(a, 13, b, N_(e)) for a, b, e in ((1, -6, "buisson_rose"), (2, -6, "buisson_ely"), (4, -6, "buisson_blanc"), (5, -6, "buisson_rose"), (1, -4, "buisson_ely"), (1, -5, "caisse_fleurie"), (3, -6, "caisse_fleurie"))]; q.set(4, 10, -7, N_("masque_rire" if q is p else "masque_pleurs")); q.libre(4, 8, -6, LM)
        # --- la travee de cote : colonnette, renfoncement de bois sombre, banniere turquoise, fenetre haute et sa jardiniere
        q.box(-1, 2, -1, 2, 9, -1, "air"); q.box(-1, 2, 0, 2, 9, 0, "dark_oak_planks"); [q.box(a, 2, -1, a, 9, -1, COL) for a in (-1, 2)]; [q.set(a, y, -1, MO) for a in (-1, 2) for y in (2, 9)]; q.box(-1, 10, -1, 1, 10, -1, PC); q.box(-1, 11, -1, 0, 11, -1, FT); q.box(0, 13, 0, 1, 15, 0, CRO); q.box(-1, 13, -1, -1, 15, -1, PC); q.box(2, 13, -1, 2, 15, -1, PC); q.box(-1, 16, -1, 2, 16, -1, esc(MO, "south", True)); [q.libre(a, 13, -1, N_("jardiniere_rose")) for a in (0, 1)]; q.set(0, 2, -3, MO); q.set(0, 3, -3, N_("muse_lyre" if q is p else "muse_masque")); q.libre(0, 1, -4, "air")
        # --- la tour du bout : socle, assises en relief, corbeaux, couronne et lanterne
        q.box(-4, 1, -3, -2, 19, 0, PC); q.box(-5, 1, -4, -1, 1, 1, MO); [q.libre(a, 2, b, esc(PC, f)) for a in range(-5, 0) for b in range(-4, 2) for f in ("south" if b == -4 else "north" if b == 1 else "east" if a == -5 else "west" if a == -1 else None,) if f]
        for y, m_ in ((7, MO), (13, MO)): [q.libre(a, y, b, esc(m_, f, True)) for a in range(-5, 0) for b in range(-4, 2) for f in ("south" if b == -4 else "north" if b == 1 else "east" if a == -5 else "west" if a == -1 else None,) if f]
        q.box(-3, 9, -3, -3, 11, -3, CRO); [q.libre(a, 18, b, esc(PC, f, True)) for a in range(-5, 0) for b in range(-4, 2) for f in ("south" if b == -4 else "north" if b == 1 else "east" if a == -5 else "west" if a == -1 else None,) if f]; q.box(-5, 19, -4, -1, 19, 1, PC); q.box(-5, 20, -4, -1, 20, 1, dal(MO)); q.box(-4, 20, -3, -2, 21, 0, PC); q.box(-4, 22, -3, -2, 22, 0, dal(MO)); q.set(-3, 22, -2, MO); q.set(-3, 23, -2, LD); [q.set(a, 20, b, PIL) for a in (-5, -1) for b in (-4, 1)]
        [q.libre(a, y, -4, N_("bossage_"+"abcd"[int(r.integers(4))])) for a in range(-4, -1) for y in range(3, 19) if r.random() < .62]; [q.libre(-5, y, b, N_("bossage_"+"abcd"[int(r.integers(4))], "west")) for b in range(-3, 1) for y in range(3, 19) if r.random() < .55]
    for q, c0 in ((p, 6), (p, 21)): [q.set(c0+1-c if 0 else c0+c, 9-l, -2, N_(f"etendard_rose_{c}_{l}")) for c in range(2) for l in range(5)]
    for c0 in (0, 27): [p.set(c0+c, 8-l, -1, N_(f"etendard_turquoise_{c}_{l}")) for c in range(2) for l in range(5)]
    # --- le pignon entre les deux toits, puis le grand toit en marches, sa rive epaisse et ses corbeaux
    G_ = lambda a: 25-(ux(a)+1)//2
    for a in range(-1, 30): p.box(a, 13, 0, a, G_(a)-2, 0, PC) if G_(a)-2 >= 13 else None; p.box(a, 13, 11, a, G_(a)-2, 11, PC)
    for q in C2: q.box(0, 13, 0, 1, 15, 0, CRO)
    toit_marches(p, -2, 30, -2, 13, lambda a, b: G_(a) if -2 <= a <= 30 and -2 <= b <= 13 else None)
    for a in range(-2, 31):
        y = G_(a); [p.set(a, y-1, b, TT) for b in (-2, 13)]; p.box(a, y-1, -1, a, y-1, 12, "dark_oak_planks"); [p.box(a, y-3, b, a, y-2, b, PC) for b in (-1, 12)]; bord = ux(a) % 2 == 0; [p.set(a, y-4, b, esc(MO, f, True)) for b, f in ((-1, "south"), (12, "north")) if p.get(a, y-4, b) <= 1]; p.libre(a, y-3, -2, N_("denticules")) if ux(a) > 3 else None; p.libre(a, y-3, 13, N_("denticules", "south"))
    # --- l'auvent : son bord monte au-dessus de l'arc, chaque rang recule et se resserre
    E_a = lambda a: 13 if ux(a) >= 7 else 14 if ux(a) >= 4 else 15
    def auvent(a, b):
        if not (4 <= a <= 24 and -5 <= b <= 0): return None
        return min(E_a(a)+(b+5), 14+(11-ux(a))//2+(2 if ux(a) <= 6 else 1 if ux(a) <= 8 else 0))
    toit_marches(p, 4, 24, -5, 0, auvent, None, True); [p.libre(a, auvent(a, b)+1, b, N_("faitiere", "east")) for a in (8, 14, 20) for b in range(-5, 0) if auvent(a, b)]
    for a in range(5, 24): p.box(a, 13, -1, a, E_a(a)-1, -1, PC); p.libre(a, E_a(a)-1, -4, "dark_oak_planks"); p.libre(a, E_a(a)-1, -3, "dark_oak_planks"); p.libre(a, E_a(a)-1, -2, "dark_oak_planks"); p.libre(a, E_a(a)-1, -5, N_("chevrons"))
    [q.box(4, 13, b, 4, 13, b, TT) for q in C2 for b in range(-5, 0) if q.get(4, 13, b) <= 1]; [p.libre(a, y, -6, N_("volute" if s else "volute")) for a, y, s in ()]
    [q.libre(a, E_a(a)-2, -4, LPD) for q in C2 for a in (9, 12)]
    # --- la lanterne de pierre, au sommet
    p.box(12, 22, -3, 16, 26, 1, PC); p.box(13, 23, -3, 15, 25, -2, "air"); p.box(13, 23, -1, 15, 25, -1, CRO); p.set(14, 23, -2, PC); p.set(14, 24, -2, LD); p.box(12, 22, -4, 16, 22, -4, esc(MO, "south", True)); [p.libre(a, y, -4, N_("bossage_"+"acd"[(a+y) % 3])) for a in (12, 16) for y in range(23, 26)]; p.box(12, 26, -4, 16, 26, -4, N_("denticules")); [p.libre(a, 26, b, esc(PC, f, True)) for a, f in ((11, "east"), (17, "west")) for b in range(-3, 2)]; p.box(11, 27, -4, 17, 27, 2, MO); p.box(12, 28, -3, 16, 28, 1, dal(PC)); p.box(13, 28, -2, 15, 28, 0, PC); p.set(14, 29, -1, MO); p.set(14, 30, -1, LD); [p.set(a, 28, b, PIL) for a in (11, 17) for b in (-4, 2)]
    # --- les flancs et le dos : pilastres, arcs aveugles, fenetres, corniches, pierres en relief
    for f, L_ in (("west", 12), ("east", 12), ("south", 31)):
        q = F(p, f, -1, 0, 29, 11); n = 2 if L_ == 12 else 5; pas = (L_-1)/n; [q.box(int(round(i*pas))-(1 if i == n else 0), 1, -1, int(round(i*pas))+(0 if i in (0, n) else 0)+(1 if i == 0 else 0), 15, -1, PC) for i in range(n+1)]; q.box(-1, 1, -1, L_, 2, -1, MO); q.box(-1, 2, -1, L_, 2, -1, esc(MO, "south")); q.box(0, 10, -1, L_-1, 10, -1, FT); corniche(q, -1, L_, 9); corniche(q, -1, L_, 16); [q.libre(a, 15, -1, N_("denticules")) for a in range(L_)]
        for i in range(n):
            c = int(round((i+.5)*pas)); baie(q, c-1, c+1, 4, 7, "o:pierre_spirale" if (i % 2 and L_ > 12) else CRO); fenetre(q, c, 12, 1, 2, volets=True, bac=True); [q.libre(a, y, -1, N_("bossage_"+"abcd"[int(r.integers(4))])) for a in range(c-2, c+3) for y in range(3, 15) if r.random() < .33]
        verdure(q, 0, L_-1, 9, .5, 5, .5, b=-2)
    [p.set(c0+c, 15-l, 13, N_(f"etendard_turquoise_{c}_{l}", "south")) for c0 in () for c in range(2) for l in range(5)]; q = F(p, "south", -1, 0, 29, 11); q.box(14, 17, 0, 16, 19, 0, CRO); [q.box(a, 16, -1, a, 20, -1, PC) for a in (13, 17)] if 0 else None
    # --- ce qui est sur la scene
    [p.set(a, 3, -1, N_("feu_de_rampe")) for a in (8, 9, 19, 20)]
    for a in range(13, 16): [p.set(a, 3, b, N_("tapis_rose" if a != 14 else "tapis_creme")) for b in range(0, 7)]
    p.box(12, 3, 7, 16, 3, 9, dal(PC)); p.box(13, 3, 8, 15, 3, 9, PC); p.set(14, 4, 9, N_("vase_cerisier")); [p.set(a, 4, 9, N_("grand_brasero")) for a in (13, 15)]
    [p.set(a, y, b, N_(e, f)) for a, y, b, e, f in ((9, 3, 6, "harpe", "north"), (9, 3, 8, "tabouret_turquoise", "north"), (19, 3, 6, "taiko", "north"), (20, 3, 8, "taiko", "west"), (8, 3, 9, "amphore", "north"), (20, 3, 4, "vase_cerisier", "north"), (10, 3, 9, "statue_assise", "north"), (18, 3, 9, "statue_assise", "north"), (8, 3, 4, "vase_cerisier", "north"))]
    [p.libre(a, 3, b, N_(e, f)) for a, b, e, f in ((0, 9, "penderie", "east"), (0, 7, "coiffeuse", "east"), (1, 10, "commode", "north"), (3, 10, "banc_dos", "north"), (28, 9, "etagere_tissus", "west"), (28, 7, "mannequin", "west"), (27, 10, "commode", "north"), (28, 4, "caisse_croix", "west"), (0, 4, "caisse_croix", "east"), (0, 3, "tonneau_ferre", "east"), (26, 10, "armoire", "north"))]; [p.set(a, 9, 6, LPD) for a in (2, 26)]
def autel_rond(x, y, z):
    """La thymele, au milieu de l'orchestre : deux marches rondes et un autel fleuri."""
    p = P(x, y, z)
    for a in range(-3, 4):
        for b in range(-3, 4): d = np.hypot(a, b); d < 3.3 and p.set(a, 1, b, dal("o:marbre") if d >= 1.6 else "o:marbre"); d < 1.6 and (a or b) and p.set(a, 2, b, dal(PC) if a*b == 0 else N_("buisson_rose"))
    p.set(0, 2, 0, N_("autel")); USED[p.rect(-3, -3, 3, 3)] = True
def theatre(x=624, z=172, y=70, rangs=11):
    """Les gradins en demi-cercle dans la colline, a l'ouest ; la scene sous son double toit, a l'est. Un mur d'arcs a bannieres ferme le haut."""
    d = np.hypot(X-x, Z-z); a = np.degrees(np.arctan2(Z-z, X-x)); ouest = np.abs(a) > 78; r0 = 12.; R1 = r0+2*rangs; m = (d < r0) | (X > x) & (X < x+16) & (np.abs(Z-z) < 15) | (X > x+8) & (X < x+30) & (np.abs(Z-z) < 19.5); H[m] = y; V[m] = 0; pave(m, "o:pave_clair", "o:pave_clair", "o:pave_gris", PD); WL[m] = 0
    for e, q in (("o:mosaique_turquoise", (d < 10) & (np.abs(np.cos(np.radians(a*4))*2.2+6.6-d) < .8)), ("o:mosaique_rose", (d < 10) & (np.abs(np.cos(np.radians(a*4+45*4))*1.6+3.6-d) < .6)), ("o:mosaique_creme", np.abs(d-10.4) < .5), (PC, d < 1.2)): T[q & m] = pid(e)
    g = ouest & (d >= r0) & (d < R1+4) & (S > 2); k = np.clip(((d-r0)/2).astype(int), 0, rangs-1); dedans = (d-r0) % 2; allee = np.abs((np.abs(a)-78) % 34) < 57/np.maximum(d, 1)*1.6; allee &= g; h = y+1+k
    H[g] = np.where(d < R1, h, y+rangs)[g]; V[g] = 0; USED[g] = True; U[g] = pid(RG); T[g] = np.where(allee | (d >= R1), pid("o:pave_clair"), np.where(dedans < 1, pid(PC), pid("o:pave_gris")))[g]
    for i, j in zip(*np.nonzero(g & (d < R1))):   # chaque rang : une assise de pierre, un passage ; les allees montent par demi-marches
        hh = int(H[i, j]); kk = int(k[i, j]); av = dedans[i, j] < 1
        if av: V[i, j, hh-Y0] = pid(dal(PC)) if not allee[i, j] else pid(dal("o:pave_clair")); H[i, j] = hh-1; T[i, j] = pid(PC)
    L = g & (d >= R1+2.4)   # le mur du haut
    for i, j in zip(*np.nonzero(L)):
        t = (np.abs(a[i, j])*np.pi/180*R1) % 7; u = min(t, 7-t); base = y+rangs; pile = u < 1.3; porte = np.abs(np.abs(a[i, j])-(78+34*1.5)) < 3 or np.abs(a[i, j]) > 177
        haut = 6; ouv = not pile and (int(max(0, 2.4-u)) if 0 else (0 if u > 2.4 else 1 if u > 1.8 else 2)); c = V[i, j]; c[base+1-Y0:base+haut+1-Y0] = pid(PC); c[base+haut-Y0] = pid(FG if d[i, j] < R1+3.4 else PC)
        if not pile: c[base+(1 if porte else 2)-Y0:base+5-ouv-Y0] = 0; not porte and d[i, j] < R1+3.4 and c.__setitem__(base+1-Y0, pid(PC))
        else: d[i, j] < R1+3.4 and abs(u) < .5 and c.__setitem__(base+haut+1-Y0, pid(PIL)); d[i, j] < R1+3.4 and abs(u) < .5 and c.__setitem__(base+haut+2-Y0, pid(LD))
    for s in (-1, 1):   # les murs de bout, en gradins
        for r_ in np.arange(r0, R1+4, .4):
            t = np.radians(78*s); i, j = I(x+r_*np.cos(t), z+r_*np.sin(t)); hh = y+1+min(rangs-1, int((r_-r0)/2)); V[i, j, max(0, min(int(H[i, j]), y)-6-Y0):hh+2-Y0] = pid(PC); V[i, j, hh+2-Y0] = pid(dal(MO)); USED[i, j] = True; H[i, j] = max(H[i, j], y-6)
            for e in range(1, 6): u_, w_ = I(x+r_*np.cos(t)+e*.6, z+(r_*abs(np.sin(t))+0)*s*1+0); 
    # le dos des gradins : la ou le sol tombe, des piliers creme et des arcs aveugles
    dos = ouest & (d >= R1+4) & (d < R1+5) & (S > 2)
    for i, j in zip(*np.nonzero(dos)):
        g_ = int(H[i, j]); base = y+rangs
        if base-g_ < 4 or USED[i, j]: continue
        t = (np.abs(a[i, j])*np.pi/180*(R1+4.5)) % 8; u = min(t, 8-t); c = V[i, j]; USED[i, j] = True; c[base-Y0:base+1-Y0] = pid(PC)
        for haut in range(base, g_, -10):
            bas = max(g_, haut-10); c[max(bas, haut-(9 if u < 1.4 else 2 if u > 3 else 3 if u > 2 else 4))+1-Y0:haut+1-Y0] = pid(PC); haut == base or c.__setitem__(haut-Y0, pid(MO))
        if u < 1.4: c[g_+1-Y0:base+1-Y0] = pid(PC)
        else:   # la verdure descend dans les arcs
            f_ = ("west" if X[i, j] < x else "east") if abs(X[i, j]-x) > abs(Z[i, j]-z) else ("north" if Z[i, j] < z else "south"); l_ = int((noise(X[i, j]/3., Z[i, j]/3., 1960)+.55)*11)
            for yy in range(base, max(g_, base-l_), -1): c[yy-Y0] <= 1 and c.__setitem__(yy-Y0, pid(N_("verdure_fleurie" if (i+yy) % 4 == 0 else "glycine_cascade" if yy == base-l_+1 and i % 3 == 0 else "verdure_a", f_)))
    autel_rond(x, y, z)
    skene(P(x+17, y, z+14, 3))
    [P(x+int(11*np.cos(np.radians(t))), y, z+int(11*np.sin(np.radians(t)))).libre(0, 1, 0, N_(e)) for t, e in ((62, "grand_brasero"), (-62, "grand_brasero"), (70, "caisse_fleurie"), (-70, "caisse_fleurie"))]
# ------------------------------------------------------------------ 5. le port
def phare(p, h=24):
    """Un phare octogonal qui se resserre, une galerie de pierre, un belvedere ouvert autour du feu sous un toit turquoise ; l'escalier tourne dedans. La porte regarde +b."""
    p.box(-5, 1, -5, 5, h+14, 5, "air"); p.sol(-4, -4, 4, 4, PD, RG); huit = lambda a, b: max(abs(a), abs(b), (abs(a)+abs(b))*.72)
    for y in range(1, h+1):
        r = 4.6-1.1*y/h
        for a in range(-5, 6):
            for b in range(-5, 6):
                if huit(a, b) <= r and max(abs(a), abs(b)) > 2: p.set(a, y, b, RG if y <= 2 else FT if y in (h//3, 2*h//3) else PC)
    [p.set(a, 0, b, PD) for a in range(-4, 5) for b in range(-4, 5) if huit(a, b) <= 4.5]
    for a in range(-5, 6):   # la galerie du haut
        for b in range(-5, 6):
            d = huit(a, b)
            if d <= 5: p.set(a, h+1, b, PD if d <= 4 else MO); d > 4 and p.set(a, h+2, b, PIL if abs(a) == abs(b) else RAM if abs(b) >= abs(a) else N_("rambarde", "east"))
            if 3.3 < d <= 4.2: p.libre(a, h, b, dal(PC, True))
    p.box(-2, h+1, -2, 2, h+1, 2, "spruce_planks"); p.box(0, 1, 0, 0, h, 0, f"{POU}[axis=y]"); spirale(p, -2, -2, 1, h+1, 5)
    q = F(p, "south", -4, -4, 4, 4); q.box(3, 1, 0, 5, 4, 1, PC); q.box(4, 1, 0, 4, 3, 1, "air"); q.set(4, 3, 0, CRO); q.libre(3, 3, -1, LM); q.libre(5, 3, -1, LM); q.box(2, 5, -1, 6, 5, -1, MO)
    for f in NSEW: q = F(p, f, -4, -4, 4, 4); [q.box(4, y, 0, 4, y+1, 1, "air") or q.box(4, y, 1, 4, y+1, 1, CRO) for y in ((7, 14, 20) if f != "north" else (8, 15))]
    p.box(-1, h+2, -1, 1, h+2, 1, PC); [p.box(a, h+3, b, a, h+5, b, CRO.replace("north", "north" if b else "east") if a == 0 or b == 0 else PC) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]; p.box(0, h+3, 0, 0, h+5, 0, "sea_lantern"); p.box(-1, h+6, -1, 1, h+6, 1, PC); [p.box(a, h+2, b, a, h+6, b, PC) or p.set(a, h+2, b, MO) for a in (-3, 3) for b in (-3, 3)]; p.box(-3, h+7, -3, 3, h+7, 3, DO); croupe(p, -3, -3, 3, 3, h+7, 1)
def bateau(x, z, r=0, l=17, voile="blanche", y=62):
    """Un bateau de peche a un mat : coque de planches et lisse claire, etrave relevee, abri turquoise a l'arriere, voile a bandes. L'avant est vers -b."""
    p = P(x, y, z, r); D, S_ = "dark_oak_planks", "spruce_planks"; larg = lambda b: 0 if b < 1 else 1 if b < 3 else 2 if b < 6 or b == l-1 else 3
    for b in range(l):
        w = larg(b); haut = 3 if b < 2 else 2 if b < 4 or b > l-5 else 1
        for a in range(-w, w+1):
            bord = abs(a) == w or b == l-1
            if bord: p.box(a, 0, b, a, haut, b, D); p.set(a, haut+1, b, dal(S_)); p.set(a, haut, b, S_)
            else: p.box(a, -1, b, a, -1, b, D); p.set(a, 0, b, S_); p.box(a, 1, b, a, 8, b, "air")
        w > 1 and b % 4 == 1 and [p.libre(s*(w+1), 1, b, f"spruce_trapdoor[facing={'west' if s < 0 else 'east'},half=top,open=true]") for s in (-1, 1)] if 0 else None
    p.box(0, 3, -1, 0, 4, -1, D); p.set(0, 5, -1, LD); p.set(0, 4, -2, dal(D)); p.set(0, 1, l, D); p.set(0, 0, l, D); m_ = 6; p.box(0, 1, m_, 0, 13, m_, f"{POU}[axis=y]"); p.set(0, 14, m_, FO); p.set(0, 15, m_, "o:etendard_rouge[facing=north]" if 0 else FO)
    for a in range(-3, 4): p.set(a, 12, m_-1, dal(D, True)); 
    for yy in range(6, 12):
        g = 2 if 7 <= yy <= 9 else 1
        for a in range(-3, 4):
            if abs(a) == 3 and yy == 6: continue
            p.set(a, yy, m_-1-g+(1 if abs(a) == 3 and g > 1 else 0), f"o:toile_{voile}" if a % 2 else "o:toile_"+("turquoise" if voile == "blanche" else "blanche"))
    for yy in range(4, 12): p.libre(0, yy, m_+12-yy if m_+12-yy < l-4 else l-5, "chain[axis=z]") if 0 else None
    [p.box(a, 1, b, a, 3, b, FO) for a in (-2, 2) for b in (l-5, l-2)]; [p.set(a, 4, b, dal(TT, a in (-3, 3)) if a in (-3, 3) else dal(TT)) for a in range(-3, 4) for b in range(l-6, l)] if 0 else [p.set(a, 4, b, dal(TT)) for a in range(-2, 3) for b in range(l-6, l)]; [p.set(0, 5, b, dal(TT)) for b in range(l-5, l-1)]
    [p.libre(a, 1, b, N_(e)) for a, b, e in ((-1, 4, "rouleau_corde"), (1, 8, "tonneau_ferre"), (-2, 8, "caisse_croix"), (2, 9, "etal_poissons"), (-1, l-3, "caisse_croix"), (1, l-3, "tonneau_ferre"))]; p.set(0, 3, l-4, LPD)
def chantier(p):
    """Le chantier naval : une coque en construction sur sa cale, des couples nus d'un cote, un hangar ouvert. L'eau est vers -b."""
    l = 18; p.box(-9, 1, -2, 14, 14, l+6, "air")
    for b in range(-3, l+2): [p.set(a, 0, b, "spruce_planks" if a % 2 else "dark_oak_planks") for a in range(-6, 7)]
    for b in range(0, l, 3): p.box(-3, 1, b, 3, 1, b, f"{POU}[axis=x]"); [p.box(a, 1, b, a, 2, b, f"{POU}[axis=y]") for a in (-4, 4)]
    p.box(0, 2, 0, 0, 2, l-1, f"{POU}[axis=z]")
    for b in range(l):
        t = b/(l-1); w = 4*min(1, (t*2.6)**.7)*(1-.3*max(0, t-.75)*4)
        for h in range(5):
            a = int(round(w*min(1, .45+.2*h)))
            for s in (-1, 1):
                if b % 3 == 0: p.set(s*a, 3+h, b, f"{POU}[axis=y]")
                elif h < (4 if s < 0 else 2-(b > 9)): p.set(s*a, 3+h, b, "spruce_planks")
        b % 3 == 0 and p.box(-int(w*.45), 3, b, int(w*.45), 3, b, f"{POU}[axis=x]")
    p.box(0, 3, -1, 0, 8, -1, f"{POU}[axis=y]"); p.box(-1, 3, l-1, 1, 6, l-1, "spruce_planks")
    for a in (-6, 6): [p.box(a, 1, b, a, 6, b, f"{POU}[axis=y]") for b in (1, 8, 15)]; p.box(a, 5, 1, a, 5, 15, "spruce_slab[type=bottom]"); [p.set(a, 7, b, LD) for b in (1, 15)]
    [p.set(a, 1, 16-i, esc("spruce_planks", "north")) for i in range(0) for a in (6,)]
    # le hangar : quatre poteaux, un toit turquoise, l'etabli
    p.box(8, 0, 2, 14, 0, 14, PD); p.sol(8, 2, 14, 14, PD, RG); [p.box(a, 1, b, a, 5, b, f"{POU}[axis=y]") for a in (8, 14) for b in (2, 8, 14)]; p.box(14, 1, 3, 14, 4, 13, "o:crepi_blanc"); [p.box(14, 1, b, 14, 4, b, f"{POU}[axis=y]") for b in (5, 11)]; [p.box(a, 5, 2, a, 5, 14, f"{POU}[axis=z]") for a in (8, 14)]; deux_pans(p, 8, 1, 14, 15, 6, "z", 1); [p.box(9, 6, b, 13, 6, b, f"{POU}[axis=x]") for b in (2, 8, 14)]
    [p.libre(a, 1, b, N_(e, "west")) for a, b, e in ((13, 4, "etabli"), (13, 5, "etabli"), (13, 7, "tonneau_ferre"), (13, 9, "caisse_croix"), (13, 10, "rouleau_corde"), (13, 13, "caisse_croix"))]; p.libre(13, 1, 12, "stonecutter[facing=west]"); [p.box(10, 1, b, 11, 1+(b % 2), b, f"{POU}[axis=z]") for b in (4, 5, 6)]; [p.set(11, 5, b, LPD) for b in (5, 11)]; p.libre(10, 1, 11, "anvil[facing=north]")
def jetee(x0, x1, z0, z1, y=65):
    """Une digue de pierre qui avance dans la mer."""
    for x in range(x0, x1+1):
        for z in range(z0, z1+1): i, k = I(x, z); g = min(int(H[i, k]), y); V[i, k, max(0, g+1-Y0):y-Y0] = pid((RG, RG, RM, "o:falaise_claire")[int(rnd[i, k]*4)]); V[i, k, y-Y0] = pid(PC if z in (z0, z1) or x == x1 else (PD, "o:pave_gris", "o:pave_clair")[int(rnd[i, k]*3)]); V[i, k, y+1-Y0:] = 0; USED[i, k] = True
    for x in range(x0, x1+1):
        for z, s in ((z0-1, 1), (z1+1, 1)):   # des enrochements au pied
            i, k = I(x, z); rnd[i, k] < .6 and V[i, k, 62-Y0] in (0, 2) and V.__setitem__((i, k, slice(max(0, int(H[i, k])+1-Y0), int(60+3*rnd[i, k]*1.6)-Y0+1)), pid(RG if rnd[i, k] < .3 else RM))
        for z in (z0, z1): V[(*I(x, z), y+1-Y0)] = pid(PIL if (x-x0) % 8 == 0 else RAM); (x-x0) % 8 == 0 and V.__setitem__((*I(x, z), y+2-Y0), pid(LD))
def embarcadere(x0, x1, zc, y=65, t=9):
    """Un ponton de bois de cinq de large, en T au bout."""
    pl = lambda x, z: V.__setitem__((*I(x, z), y-Y0), pid("spruce_planks")); pieu = lambda x, z: (V.__setitem__((*I(x, z), slice(max(0, int(H[I(x, z)])+1-Y0), y+2-Y0)), pid(f"{POU}[axis=y]")), V.__setitem__((*I(x, z), y+2-Y0), pid(LD)))
    for x in range(x0, x1+1):
        for z in range(zc-2, zc+3): pl(x, z); USED[I(x, z)] = True
        for z in (zc-2, zc+2): pieu(x, z) if (x-x0) % 7 == 3 else V.__setitem__((*I(x, z), y+1-Y0), pid(N_("cordage")))
    for x in range(x1-4, x1+1):
        for z in range(zc-t, zc+t+1): pl(x, z); USED[I(x, z)] = True; V[(*I(x, z), y+1-Y0)] = 0
    for z in range(zc-t, zc+t+1): x1 and (pieu(x1, z) if (z-zc+t) % 6 == 0 else V.__setitem__((*I(x1, z), y+1-Y0), pid(N_("cordage", "east")))); abs(z-zc) > 2 and (pieu(x1-4, z) if (z-zc+t) % 6 == 0 else V.__setitem__((*I(x1-4, z), y+1-Y0), pid(N_("cordage", "east"))))
def aqueduc(x0, x1, z, y, larg=9):
    """Des arches de pierre d'un versant a l'autre, l'eau coule dessus."""
    for x in range(x0, x1+1):
        t = (x-x0) % larg; u = abs(t-(larg-1)/2); pile = u > (larg-1)/2-1.6 or x in (x0, x1); r = (larg-3)/2
        for v in range(-1, 2):
            i, k = I(x, z+v); g = int(H[i, k])
            if g >= y: V[i, k, y+1-Y0:y+5-Y0] = 0; H[i, k] = y; T[i, k] = pid(PC)
            c = V[i, k]; c[y-1-Y0:y+1-Y0] = pid(PC)
            if pile and not RUE[i, k]: c[max(0, g+1-Y0):y-Y0] = pid(PC); USED[i, k] = True
            else: b = int(y-2-(0 if u < r*.55 else 1 if u < r*.85 else 2)); c[b+1-Y0:y-Y0] = pid(PC); yb = (g+y)//2 if 0 else None
            c[y+1-Y0] = pid(PC) if v else 2; v and (x-x0) % larg == 0 and c.__setitem__(y+2-Y0, pid(LD))
        for v in (-2, 2): i, k = I(x, z+v); V[i, k, y-Y0] <= 1 and V.__setitem__((i, k, y-Y0), pid(f"o:moulure_escalier[facing={'south' if v < 0 else 'north'},half=top,shape=straight]")); pile and int(H[i, k]) < y-4 and rnd[i, k] < .5 and [V[i, k, y-1-j-Y0] <= 1 and V.__setitem__((i, k, y-1-j-Y0), pid(N_("verdure_a" if j else "verdure_fleurie", "north" if v < 0 else "south"))) for j in range(int(rnd[i, k]*8)+1)]
RUE = np.zeros((N, N), bool); RL = np.zeros((N, N), np.float32)
