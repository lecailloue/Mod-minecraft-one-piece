"""La cite d'Elyshimasi : une bibliotheque de morceaux (baies, pignons a gradins, toits, corniches, rambardes, volees...) et des batiments
dessines un par un d'apres les images du projet, un bloc du jeu pour un bloc de l'image.
Le crayon regarde la facade : a va vers la droite, b vers le fond, y vers le haut. F() donne le meme crayon pour les autres murs."""
from quartier import *
MO, PD, RG, RM = "o:moulure", "o:roche_dallee", "o:falaise_grise", "o:falaise_moussue"; N_ = lambda n, f="north": f"o:{n}[facing={f}]"
LD, LPD, LM, CRO = N_("lanterne_doree"), N_("lanterne_pendue"), N_("lanterne_murale"), N_("croisee"); PIL, RAM = N_("pilier_rampe"), N_("rambarde"); POU = "stripped_dark_oak_log"
def E_(x, y, z): return P(x, y, z, 1, True)      # facade a l'est : la droite est au nord
def F(p, f, a0, b0, a1, b1):
    """Le crayon du mur f (north = facade) du rectangle : a court le long du mur vu de dehors, -b sort."""
    i = NSEW.index(f); a, b = ((a0, b0), (a1, b0), (a1, b1), (a0, b1))[i]; x, z = p.at(a, b); return P(x, p.y, z, p.r+(-i if p.m else i), p.m)
def murs4(p, a0, b0, a1, b1): return [(F(p, f, a0, b0, a1, b1), (a1-a0 if f in ("north", "south") else b1-b0)+1) for f in NSEW]
def cintre(w):
    if w <= 2: return [0]*w
    if w == 3: return [1, 0, 1]
    r = w/2; return [int(round(r-np.sqrt(max(0, r*r-(r-.5-i)**2)))) for i in range(w)]
# ------------------------------------------------------------------ les facades
def baie(q, a0, a1, y0, y1, fond=CRO, anneau=True, appui=True, clef=True, b=0):
    """Une baie en arc : le fond en retrait, l'anneau de pierre en saillie, l'appui moulure, la clef de voute."""
    w = a1-a0+1; d = cintre(w)
    for i in range(w):
        t = y1-d[i]; q.box(a0+i, y0, b, a0+i, t, b, fond)
        if anneau:
            c = min(i, w-1-i); d2 = d[i+1] if i < w//2 and i+1 < w else d[i-1] if i > 0 else d[i]; d2 = min(d2, d[i]); q.box(a0+i, t+1, b-1, a0+i, y1-d2+1, b-1, PC); g = i < w/2
            if d[i] > d2 or w <= 2 or c == 0: q.set(a0+i, t, b-1, esc(PC, "west" if g else "east", True))
    if anneau:
        for a in (a0-1, a1+1): q.box(a, y0-(1 if appui else 0), b-1, a, y1-d[0]+1, b-1, PC); q.set(a, y1-d[0], b-1, MO)
        appui and q.box(a0-1, y0-1, b-1, a1+1, y0-1, b-1, esc(MO, "south", True))
        clef and w % 2 and q.libre((a0+a1)//2, y1+1, b-2, N_("clef_voute"))
def fenetre(q, a, y, w=1, h=2, cadre=True, volets=False, bac=False):
    """Une petite fenetre en retrait : linteau et appui moules, volets ou bac a fleurs."""
    q.box(a, y, 0, a+w-1, y+h-1, 0, CRO)
    if cadre: [q.libre(i, y+h, -1, esc(MO, "south", True)) for i in range(a-(w > 1), a+w+(w > 1))]; [q.libre(i, y-1, -1, dal(MO, True) if not bac else f"o:jardiniere_rose[facing=north]") for i in range(a, a+w)]
    if volets: [q.libre(i, y+j, -1, N_("volet")) for i in (a-1, a+w) for j in range(h)]
def pilastre(q, a, y0, y1, w=1, b=-1): q.box(a, y0, b, a+w-1, y1, b, PC); q.box(a, y0, b, a+w-1, y0, b, MO); q.box(a, y1, b, a+w-1, y1, b, MO)
def corniche(q, a0, a1, y, b=-1): q.box(a0, y, b, a1, y, b, esc(MO, "south", True))
def socle_(q, a0, a1, y=1, sauf=()): [q.libre(a, y, -1, esc(MO, "south")) for a in range(a0, a1+1) if a not in sauf]
def verdure(q, a0, a1, y, dens=.6, long=3, gly=.3, b=-1):
    """Des plantes qui debordent d'un rebord et pendent, par paquets."""
    f = U0 = R.uniform(0, 6.28)
    for a in range(a0, a1+1):
        if np.sin(a*.9+f)*.5+.5 > 1-dens and q.get(a, y, b) <= 1:
            n = max(1, int(R.integers(1, long+1))); g = R.random() < gly
            for j in range(n):
                if q.get(a, y-j, b) > 1: break
                q.set(a, y-j, b, N_("glycine_cascade" if g and j == n-1 else "verdure_b" if j == n-1 else "verdure_fleurie" if R.random() < .35 else "verdure_a"))
def banniere(q, a, y, c="turquoise", b=-1): q.set(a, y, b, N_("grande_banniere_"+c)); q.set(a, y-2, b, N_("grande_banniere_bas_"+c))
def gradins_(q, L, y, lanterne=True, oculus=False):
    """Le pignon de pierre : ses marches depassent le toit, la bande du bord est en saillie sur le mur."""
    for a in range(-1, L+1):
        k = min(a+1, L-a); t = y+k; g = a+1 < L-a; mil = a+1 == L-a or a+2 == L-a or a == L-a
        0 <= a < L and q.box(a, y, 0, a, t, 0, PC); q.box(a, max(y-1, t-2), -1, a, t, -1, PC)
        if not (a in ((L-1)//2, L//2)): [q.set(a, t+1, b, esc(PC, "east" if g else "west")) for b in (0, -1)]
    a = (L-1)//2; t = y+min(a+1, L-a); [q.box(i, t+1, -1, i, t+1, 0, MO) for i in {a, L//2}]; lanterne and q.set(a, t+2, -1, LD) ; q.libre(a, t-2, -2, N_("clef_voute")); [q.set(i, y-2, -1, MO) for i in (-1, L)]; [q.libre(i, y-3, -1, N_("console_pierre")) for i in (-1, L)]
    if oculus: q.set(a, t-4, 0, CRO)
    return t+1
# ------------------------------------------------------------------ les toits
def faite(p, a0, b0, a1, b1, y): p.box(a0, y, b0, a1, y, b1, N_("faitiere", "north" if a1 > a0 else "east"))
def deux_pans(p, a0, b0, a1, b1, y, ax="x", ov=1, dessous=True):
    """Deux pans de tuiles ; le faitage suit ax. y : la premiere rangee, posee sur la tete des murs."""
    lo, hi = (b0-ov, b1+ov) if ax == "x" else (a0-ov, a1+ov); i = 0; A = (lambda q, y, m: p.box(a0, y, q, a1, y, q, m)) if ax == "x" else (lambda q, y, m: p.box(q, y, b0, q, y, b1, m)); u, v = ("south", "north") if ax == "x" else ("east", "west")
    while lo < hi:
        A(lo, y+i, esc(TT, u)); A(hi, y+i, esc(TT, v))
        if dessous and i >= ov: [A(q, y+i, "dark_oak_planks") for q in ((lo+1, hi-1) if hi-lo > 2 else ())]
        lo += 1; hi -= 1; i += 1
    if lo == hi: A(lo, y+i, N_("faitiere", "north" if ax == "x" else "east")); A(lo, y+i-1, TT); i += 1
    return y+i-1
def chevrons(q, L, y): [q.libre(a, y, -1, N_("chevrons")) for a in range(0, L)]
def croupe(p, a0, b0, a1, b1, y, ov=1, sommet="lanterne"):
    """Un toit a quatre pans, avant-toit de chevrons, epis aux coins releves."""
    for q, L in murs4(p, a0, b0, a1, b1): chevrons(q, L, y-1)
    c0, d0, c1, d1, i = a0-ov, b0-ov, a1+ov, b1+ov, 0; [p.set(a, y, b, TT) for a in (c0, c1) for b in (d0, d1)]; [p.set(a, y+1, b, dal(TT)) for a in (c0, c1) for b in (d0, d1)]
    while c0 < c1 and d0 < d1:
        if i: p.box(c0+1, y+i, d0+1, c1-1, y+i, d1-1, "dark_oak_planks") if min(c1-c0, d1-d0) > 2 else None
        p.box(c0, y+i, d0, c1, y+i, d0, esc(TT, "south")); p.box(c0, y+i, d1, c1, y+i, d1, esc(TT, "north")); p.box(c0, y+i, d0+1, c0, y+i, d1-1, esc(TT, "east")); p.box(c1, y+i, d0+1, c1, y+i, d1-1, esc(TT, "west"))
        if not i: [p.set(a, y+1, b, "o:tuile_turquoise_dalle[type=bottom]") for a in (c0, c1) for b in (d0, d1)]
        c0 += 1; d0 += 1; c1 -= 1; d1 -= 1; i += 1
    a, b = (c0+c1)//2, (d0+d1)//2
    if c0 == c1 and d0 == d1 or c0 > c1 and d0 > d1: a, b = min(c0, c1), min(d0, d1); p.set(a, y+i-(c0 > c1), b, TT); i += 1-(c0 > c1); [p.set(a+q, y+i-1, b+w, TT) for q in ((0, 1) if c0 > c1 else (0,)) for w in ((0, 1) if c0 > c1 else (0,))]
    elif c0 >= c1: faite(p, a, d0, a, d1, y+i)
    else: faite(p, c0, b, c1, b, y+i)
    if sommet == "lanterne": p.set(a, y+i, b, MO); p.set(a, y+i+1, b, LD); return y+i+1
    if sommet: p.set(a, y+i+(c0 != c1 or d0 != d1), b, N_(sommet))
    return y+i
def cheminee_(p, a, b, y0, y1): p.box(a, y0, b, a+1, y1, b+1, PC); p.box(a, y1, b, a+1, y1, b+1, MO); p.set(a, y1+1, b, LD)
# ------------------------------------------------------------------ les rambardes, les volees, les terrasses
def rail(p, a0, b0, a1, b1, y=1, pas=6, bouts=True, lum=2):
    """Piliers creme a lanternes et rambarde de bois entre eux."""
    L = max(abs(a1-a0), abs(b1-b0)); da, db = np.sign(a1-a0), np.sign(b1-b0); n = max(1, round(L/pas)); pil = {round(i*L/n) for i in range(n+1)}; f = "north" if da else "east"
    for i in range(L+1):
        a, b = a0+da*i, b0+db*i
        if i in pil and (bouts or 0 < i < L): p.set(a, y, b, PIL); p.set(a, y+1, b, LD) if lum == 1 or sorted(pil).index(i) % lum == 0 else None
        elif i not in pil: p.set(a, y, b, N_("rambarde", f))
VOLEES = []   # chaque escalier (crayon, largeur, longueur) : rien ne doit se poser devant ni en haut (jardins.py)
def volee(p, w, n, h, cote=(1, 1), lum=True, m="o:marbre"):
    """Une volee de n blocs vers le fond qui monte de h ; limons creme en gradins, piliers a lanternes aux deux bouts."""
    PASSAGES.append((p.at(w//2, -2), p.y, p.at(w//2, n+1), p.y+h)); VOLEES.append((p, w, n))
    for b in range(n):
        y, y0 = int((b+1)*h/n+1e-6), int(b*h/n+1e-6); i, k = p.rect(-1, b, w, b); USED[i, k] = True; H[i, k] = p.y+y; T[i, k] = pid(PC); U[i, k] = pid(RG); p.box(-1, y-3, b, w, y, b, PC); p.box(-1, y+1, b, w, y+7, b, "air")
        for a in range(w): p.set(a, y, b, esc(m, "south") if y > y0 else m)
        for a, c in ((-1, cote[0]), (w, cote[1])):
            if c: p.set(a, y+1, b, PC if y > y0 else PC); y > y0 and p.set(a, y+1, b, esc(PC, "south")) if 0 else None
    for a, c in ((-1, cote[0]), (w, cote[1])):
        if c:
            for b, y in ((0, int(h/n+1e-6)), (n-1, h)): p.box(a, y, b, a, y+1, b, PC); p.set(a, y+2, b, PIL); lum and p.set(a, y+3, b, LD)
PAV = ("o:pave_gris", "o:pave_gris", "o:pave_clair", PD)
TERRASSES = []
def terrasse(x0, z0, x1, z1, y, top=PAV, bord="nesw", pas=7, garde="nesw", bande=True):
    """Une terrasse dans la pente : dallage, bordure creme, mur de soutenement sur les cotes qui tombent, rambarde et plantes qui debordent."""
    plat(x0, z0, x1, z1, y, top, RG, 3); TERRASSES.append((x0, z0, x1, z1, y))
    if bande:
        for x in range(x0, x1+1):
            for z in (z0, z1): T[x-X0, z-Z0] = pid(PC)
        for z in range(z0, z1+1):
            for x in (x0, x1): T[x-X0, z-Z0] = pid(PC)
    p = P(x0, y, z0); W, D = x1-x0, z1-z0
    for f, c in (("north", "n"), ("east", "e"), ("south", "s"), ("west", "w")):
        if c not in bord: continue
        q = F(p, f, 0, 0, W, D); L = (W if f in ("north", "south") else D)+1
        for a in range(L):
            bas = q.h(a, -1)
            if bas < -1:
                for j in range(0, max(bas, -14), -1): q.set(a, j, 0, PC if j > -2 else (RG, RG, "o:falaise_claire", RM)[int(R.integers(4))])
                q.libre(a, 0, -1, esc(MO, "south", True))
        if c in garde: [None for _ in ()]; rail_libre(q, L, pas)
        verdure(q, 0, L-1, -1, .55, 4, .35)
def rail_libre(q, L, pas):
    """La rambarde du bord, seulement la ou le vide est derriere."""
    for a in range(L):
        if q.h(a, -1) > -2 or q.get(a, 1, 0) > 1: continue
        if a % pas == 0 or a == L-1 or q.h(a-1, -1) > -2 or q.h(a+1, -1) > -2: q.set(a, 1, 0, PIL); (a % (2*pas) == 0 or a == L-1) and q.set(a, 2, 0, LD)
        else: q.set(a, 1, 0, RAM)
def porte_(q, a, y=1, w=2):
    """La grande entree : deux battants de trois blocs, montants de bois, imposte vitree en arc, anneau de pierre ; a : le battant de gauche."""
    a0, a1 = a-1, a+w; q.box(a0, y, 0, a1, y+4, 0, "dark_oak_planks"); q.box(a, y, 0, a+w-1, y+2, 0, "air"); q.box(a, y+3, 0, a+w-1, y+4, 0, CRO); q.box(a, y+3, 1, a+w-1, y+3, 1, "air")
    for i in range(w): h_ = "left" if i == 0 else "right"; [q.set(a+i, y+j, 0, f"o:ely_door[facing=south,half={k},hinge={h_},open=false]") for j, k in ((0, "lower"), (1, "upper"))]
    for i in (a0-1, a1+1): q.box(i, y, -1, i, y+3, -1, PC); q.set(i, y, -1, MO); q.set(i, y+3, -1, MO)
    q.box(a0-1, y+4, -1, a1+1, y+4, -1, PC); q.box(a0, y+4, -1, a1, y+4, -1, "air"); q.set(a0, y+4, -1, esc(PC, "west", True)); q.set(a1, y+4, -1, esc(PC, "east", True)); q.set(a0, y+3, -1, esc(PC, "west", True)) if 0 else None; q.box(a0, y+5, -1, a1, y+5, -1, PC); w % 2 and q.set((a0+a1)//2, y+5, -2, N_("clef_voute"))
# ------------------------------------------------------------------ 1. l'auberge au clocher, au bord de l'eau
def plancher(p, a0, b0, a1, b1, y, m="spruce_planks", poutres="z", pas=3):
    """Un plancher sur poutres apparentes."""
    p.box(a0, y, b0, a1, y, b1, m)
    for i in (range(a0+1, a1, pas) if poutres == "z" else range(b0+1, b1, pas)): p.box(*((i, y-1, b0, i, y-1, b1) if poutres == "z" else (a0, y-1, i, a1, y-1, i)), f"{POU}[axis={poutres}]")
def corps(p, a0, b0, a1, b1, h, socle=True):
    """Le gros oeuvre d'un corps : murs, base de granit, bandeau ; les facades viennent apres."""
    p.sol(a0, b0, a1, b1, None, RG); p.box(a0, 1, b0, a1, h, b1, PC); p.box(a0+1, 1, b0+1, a1-1, h, b1-1, "air"); p.box(a0, 0, b0, a1, 0, b1, "o:dallage_clair"); p.murs(a0, 1, b0, a1, 1, b1, RG)
def auberge(p):
    """D'apres l'image 1. a 0..43, b 0..23, l'eau devant (b < -7)."""
    p.sol(-1, -1, 44, 24, None, RG)
    # la nef : a 14..28, b 5..22
    corps(p, 14, 5, 28, 22, 14); n = F(p, "north", 14, 5, 28, 22); s = F(p, "south", 14, 5, 28, 22); deux_pans(p, 14, 6, 28, 21, 14, "z", 1); gradins_(n, 15, 15); gradins_(s, 15, 15)
    baie(n, 5, 9, 10, 17); baie(s, 5, 9, 9, 16); [pilastre(n, a, 1, 13) for a in (0, 14)]; [pilastre(s, a, 1, 13) for a in (0, 14)]; [fenetre(s, a, 2, 2, 3) for a in (2, 11)]
    # le porche : a 19..28, b 0..4
    corps(p, 19, 0, 28, 5, 6); q = F(p, "north", 19, 0, 28, 4); p.box(20, 1, 5, 27, 5, 5, "air"); p.box(19, 6, 0, 28, 6, 5, PC); deux_pans(p, 19, 1, 28, 4, 6, "z", 1, False); [p.box(a, 7, 1, a, 5+min(a-18, 29-a), 4, PC) for a in range(20, 28)]
    for a in range(-1, 11): k = min(a+1, 10-a); q.box(a, 6, 0, a, 6+k, 0, PC); q.box(a, max(5, 4+k), -1, a, 6+k, -1, PC); [q.set(a, 7+k, b, esc(TT, "east" if a < 5 else "west")) if a not in (4, 5) else q.set(a, 7+k, b, TT) for b in (0, -1)]
    q.set(4, 13, -1, MO); q.set(4, 14, -1, LD); q.set(4, 9, -2, N_("clef_voute")); porte_(q, 4); pilastre(q, 0, 1, 5); pilastre(q, 9, 1, 5); [q.libre(a, 3, -2, LM) for a in (1, 8)]; None
    for i, b in enumerate((-2, -3, -4)): q.box(2+0*i, 0, b, 7, 0, b, PD)
    # l'aile gauche : a 4..14, b 7..19, deux etages, pignon a gauche
    corps(p, 4, 7, 14, 19, 11); p.box(14, 1, 15, 14, 4, 17, "air"); [p.set(14, 4, b, esc(PC, f, True)) for b, f in ((15, "north"), (17, "south"))]; p.box(14, 8, 12, 14, 10, 13, "air"); g = F(p, "west", 4, 7, 14, 19); l = F(p, "north", 4, 7, 14, 19); d = F(p, "south", 4, 7, 14, 19); deux_pans(p, 5, 7, 13, 19, 11, "x", 1); [p.libre(14, y, b, PC) for y in range(15, 18) for b in range(7+y-11, 20-(y-11))]; [(p.libre(a, 11+i, 6+i, esc(TT, "south")), p.libre(a, 11+i, 20-i, esc(TT, "north"))) for a in (14, 15, 16) for i in range(7) if 11+i > 15+a-14]; [p.libre(a, 18, 13, N_("faitiere")) for a in (14, 15, 16)]; gradins_(g, 13, 12); chevrons(l, 10, 10); chevrons(d, 10, 10)
    baie(g, 5, 7, 8, 12); [fenetre(l, a, 9, 2, 2) for a in (2, 6)]; [fenetre(l, a, 2, 1, 2) for a in (3, 8)]; [fenetre(d, a, y, 2, 2, volets=True) for a in (2, 6) for y in (2, 8)]; [fenetre(g, a, 2, 2, 3) for a in (2, 9)]; [pilastre(g, a, 1, 10) for a in (0, 12)]
    # l'appentis de bois : a 0..12, b 2..6
    p.sol(-1, 0, 13, 6, PD, RG)
    for b in range(2, 7): p.box(-1, 2+b, b, 13, 2+b, b, esc(TT, "south")); b > 2 and p.box(0, 1+b, b, 12, 1+b, b, "dark_oak_planks")
    for a in (0, 6, 12): p.box(a, 1, 3, a, 4, 3, f"{POU}[axis=y]"); p.set(a, 1, 3, "dark_oak_planks"); p.box(a, 5, 4, a, 5, 6, f"{POU}[axis=z]")
    p.box(0, 4, 3, 12, 4, 3, f"{POU}[axis=x]"); [p.libre(a+e, 3, 3, esc(DO, "west" if e > 0 else "east", True)) for a in (0, 6, 12) for e in (-1, 1) if 0 <= a+e <= 12]; [p.set(a, 5, 5, LPD) for a in (3, 9)]; chevrons(F(p, "north", 0, 3, 12, 6), 13, 4) if 0 else None; rail(p, 0, 3, 0, 6, 1, 9, False)
    for a, b, e in ((2, 6, "caisse_croix"), (3, 6, "caisse_croix"), (2, 5, "tonneau_ferre"), (5, 6, "trio_amphores"), (8, 6, "tonneau_ferre"), (10, 6, "caisse_croix"), (11, 6, "tonneau_ferre"), (11, 5, "panier_osier")): p.set(a, 1, b, N_(e))
    p.set(2, 2, 6, N_("caisse_croix")); p.set(10, 2, 6, N_("panier_osier")); [p.set(a, 1, 1, N_("table_nappe", "east")) for a in (3, 4, 8, 9)]; [p.set(a, 1, b, N_("chaise_turquoise", g)) for a in (3, 4, 8, 9) for b, g in ((0, "south"), (2, "north"))]; p.set(3, 2, 1, N_("theiere")); p.set(9, 2, 1, VC)
    # l'aile droite : a 28..36, b 9..19
    corps(p, 28, 9, 37, 19, 9); r = F(p, "north", 28, 9, 37, 19); e = F(p, "south", 28, 9, 37, 19); deux_pans(p, 29, 9, 37, 19, 9, "x", 1); p.box(37, 9, 9, 37, 10, 19, PC); [p.box(37, 11+i, 10+i+1, 37, 11+i, 18-i-1, PC) for i in range(4)]; chevrons(r, 10, 8); chevrons(e, 10, 8); [fenetre(r, a, 3, 1, 2, volets=a == 4) for a in (2, 4)]; [fenetre(e, a, 3, 2, 2, volets=True) for a in (2, 6)]; p.box(28, 1, 13, 28, 4, 15, "air")
    # le clocher : a 35..42, b 8..15
    p.sol(35, 8, 42, 15, None, RG); p.box(35, 1, 8, 42, 22, 15, PC); p.box(36, 1, 9, 41, 22, 14, "air"); p.box(35, 0, 8, 42, 0, 15, "o:dallage_clair"); p.murs(35, 1, 8, 42, 1, 15, RG); p.box(35, 1, 11, 35, 3, 12, "air")
    for q, L in murs4(p, 35, 8, 42, 15):
        [pilastre(q, a, 1, 20) for a in (0, 7)]; corniche(q, -1, L, 21); q.box(-1, 22, -1, L, 22, -1, PC); [q.libre(a, 20, -1, N_("console_pierre")) for a in (2, 5)]; q.box(1, 12, 0, 6, 12, 0, "o:frise_grecque")
    for f, l_ in (("north", ((3, 5), (3, 15))), ("east", ((3, 6), (3, 15))), ("south", ((3, 9), (3, 15))), ("west", ((3, 15),))): q = F(p, f, 35, 8, 42, 15); [fenetre(q, a, y, 2, 3) for a, y in l_]
    p.box(34, 22, 7, 43, 22, 16, PC); p.box(35, 23, 8, 42, 28, 15, "air"); [p.box(a, 23, b, a+1, 28, b+1, PC) for a in (35, 41) for b in (8, 14)]; [p.box(a, 23, b, a+1, 23, b+1, MO) for a in (35, 41) for b in (8, 14)]; p.box(35, 28, 8, 42, 29, 15, PC); p.box(37, 28, 10, 40, 28, 13, DO)
    for q, L in murs4(p, 35, 8, 42, 15): q.box(2, 28, 0, 5, 28, 1, "air"); q.set(2, 28, 0, esc(PC, "west", True)); q.set(5, 28, 0, esc(PC, "east", True)); q.box(2, 23, 0, 5, 23, 0, RAM); corniche(q, -1, L, 29)
    p.box(36, 29, 9, 41, 29, 14, DO); p.box(39, 28, 12, 39, 28, 12, f"{POU}[axis=x]"); p.set(39, 27, 12, N_("grande_cloche")); croupe(p, 34, 7, 43, 16, 30, 1)
    # cheminees, plantes, lanternes, caisses
    cheminee_(p, 6, 17, 12, 21); cheminee_(p, 16, 19, 15, 23)
    verdure(l, 0, 9, 10, 0, 2); verdure(n, 0, 4, 9, .85, 4, .6); verdure(n, 10, 14, 13, .8, 5, .4); verdure(r, 0, 6, 7, .5, 3); [verdure(F(p, f, 35, 8, 42, 15), 1, 6, 11, .35, 3) for f in ("east", "north")]
    verdure(F(p, "north", 0, 6, 13, 6), 0, 0, 1, 0); q = F(p, "north", 13, 5, 18, 5); verdure(q, 0, 5, 6, .9, 4, .7); fenetre(n, 1, 2, 1, 2); fenetre(n, 3, 2, 1, 2)
    for a, b, e in ((15, 3, "caisse_croix"), (16, 3, "caisse_croix"), (16, 4, "caisse_croix"), (18, 2, "caisse_fleurie"), (29, 2, "caisse_fleurie"), (30, 7, "buisson_rose"), (31, 8, "buisson_ely"), (33, 8, "caisse_fleurie"), (34, 7, "trio_amphores")): p.libre(a, 1, b, N_(e))
    p.set(16, 2, 4, N_("panier_osier")); interieur_auberge(p)
def rideaux(q, a, y, w, h, c="rose"): [q.libre(i, y+j, 1, N_("rideau_"+c, "south")) for i in (a-1, a+w) for j in range(h)]
def interieur_auberge(p):
    """La grande salle et son bar, la cuisine, la reserve, quatre chambres et la salle de bains a l'etage, l'escalier du clocher."""
    p.box(15, 0, 6, 27, 0, 21, "o:dallage_clair")
    for a in range(16, 27):
        for b in range(6, 12): e = min(a-16, 26-a, b-6, 11-b); p.set(a, 1, b, N_("tapis_"+("turquoise" if e == 0 else "creme" if e == 1 else "rose"))) if 18 <= a <= 25 and b < 11 and 0 else None
    # l'etage : une galerie autour du vide devant la grande baie
    plancher(p, 15, 13, 27, 21, 7, poutres="x"); p.box(15, 7, 6, 16, 7, 12, "spruce_planks"); p.box(15, 7, 13, 27, 7, 13, f"{POU}[axis=x]"); [p.box(a, 1, 13, a, 6, 13, COL) for a in (17, 21, 25)]; [p.set(a, y, 13, MO) for a in (17, 21, 25) for y in (1, 6)]; p.box(17, 8, 13, 27, 8, 13, RAM); [p.set(a, 8, 13, PIL) for a in (17, 21, 25)]; [p.set(a, 9, 13, LD) for a in (17, 25)]; p.box(16, 8, 6, 16, 8, 12, N_("rambarde", "east")); p.set(16, 8, 6, PIL)
    for i in range(7): p.box(27, 1, 6+i, 27, 1+i, 6+i, "spruce_planks"); p.set(27, 1+i, 6+i, esc("spruce_planks", "south")); p.set(26, 1, 6+i, "spruce_planks") if 0 else None; i and p.set(26, 1+i, 6+i, N_("rambarde", "east"))
    p.box(26, 7, 13, 27, 7, 13, "spruce_planks"); p.box(26, 8, 13, 27, 8, 13, "air"); [p.set(27, 1, b, "barrel[facing=west]") for b in ()]; PASSAGES.append((p.at(25, 8), p.y, p.at(25, 15), p.y+7))
    # charpente et lustre
    for b in (9, 13, 17): p.box(15, 14, b, 27, 14, b, f"{POU}[axis=x]"); [p.set(a, 13, b, esc(DO, f, True)) for a, f in ((15, "west"), (27, "east"))]; p.box(21, 15, b, 21, 20, b, f"{POU}[axis=y]")
    p.box(21, 11, 9, 21, 13, 9, "chain[axis=y]"); p.set(21, 10, 9, N_("grand_lustre"))
    # le bar sous la galerie, le mur a bouteilles et a cles
    p.box(18, 1, 17, 24, 1, 17, N_("comptoir")); p.set(17, 1, 17, "dark_oak_planks"); p.set(17, 1, 18, N_("comptoir", "west")); [p.set(a, 2, 17, e) for a, e in ((17, VC), (18, N_("livre_ouvert")), (20, N_("chopes")), (22, N_("theiere")), (24, LD))]; [p.set(a, 1, 16, T_+"" if 0 else N_("tabouret_turquoise")) for a in (18, 20, 22, 24)]
    for a, e in ((17, "bouteilles"), (18, "pots"), (19, "livres"), (23, "livres"), (24, "pots"), (25, "bouteilles")): [p.set(a, y, 21, N_("etagere_"+(e if os.path.exists(f"src/main/resources/assets/onepiecemod/blockstates/etagere_{e}.json") else "pots"))) for y in (2, 3)]; p.set(a, 1, 21, "barrel[facing=north]")
    [p.set(a, y, 21, N_("porte_cles")) for a in (20, 22) for y in (3,)]; [p.set(a, 1, 21, N_("commode")) for a in (20, 21, 22)]; p.set(21, 2, 21, N_("vase_cerisier")); p.set(21, 3, 21, N_("tenture_fleur")) ; [p.set(a, 6, 15, LPD) for a in (19, 23)]
    # la cheminee, face a l'escalier
    q = F(p, "west", 15, 6, 27, 21); c = p.sub(15, 0, 9, 3) if 0 else None; f0 = P(*(lambda t: (t[0], p.y, t[1]))(p.at(15, 8)), p.r+(1 if p.m else 3) if 0 else p.r, p.m)
    for b in range(7, 12): p.box(15, 1, b, 15, 6, b, "o:pierre_creme"); p.set(15, 7, b, "spruce_planks")
    p.box(15, 1, 8, 15, 3, 10, "air"); p.box(14, 1, 8, 14, 3, 10, RG); p.box(15, 1, 8, 15, 1, 10, "campfire[facing=east,lit=true]"); p.set(15, 3, 8, esc(PC, "north", True)); p.set(15, 3, 10, esc(PC, "south", True)); [p.box(16, 1, b, 16, 3, b, PC) for b in (7, 11)]; p.box(16, 4, 7, 16, 4, 11, esc(MO, "west", True)); [p.set(16, 5, b, e) for b, e in ((7, "candle[candles=3,lit=true]"), (9, VC), (11, N_("amphore", "east")))]; p.box(16, 0, 7, 17, 0, 11, RG)
    [p.set(18, 1, b, N_("fauteuil", "west")) for b in (8, 10)]; p.set(18, 1, 9, N_("table_basse_the"))
    for a, b in ((20, 8), (23, 8), (20, 11), (23, 11)): p.set(a, 1, b, N_("table_nappe", "east")); p.set(a+1, 1, b, N_("table_nappe", "east")) ; p.set(a, 2, b, N_(pick("theiere", "chopes", "vase_cerisier"))); p.set(a+1, 2, b, "candle[candles=2,lit=true]"); [p.set(a+i, 1, b+j, N_("chaise_turquoise", g)) for i in (0, 1) for j, g in ((-1, "south"), (1, "north")) if p.get(a+i, 1, b+j) <= 1]
    [p.set(a, 1, b, N_(e, g)) for a, b, e, g in ((16, 12, "caisse_fleurie", "east"), (15, 14, "tonneau_ferre", "east"), (15, 20, "amphore", "east"), (27, 14, "vase_cerisier", "west"))]; [p.libre(15, y, b, N_("tenture_fleur", "east")) for y, b in ((3, 13), (3, 19))]; [p.libre(27, 3, b, LM.replace("north", "west")) for b in (15, 19)]; [p.libre(15, 4, b, LM.replace("north", "east")) for b in (16, 20)]
    # le porche : un vestibule
    p.box(20, 0, 1, 27, 0, 4, "o:mosaique_turquoise"); p.box(20, 1, 1, 27, 5, 4, "air"); p.box(20, 6, 1, 27, 6, 4, DO); p.set(23, 5, 3, LPD); [p.set(a, 1, b, N_(e, g)) for a, b, e, g in ((20, 1, "amphore", "east"), (27, 1, "amphore", "west"), (20, 3, "banc_dos", "west" if 0 else "east"), (27, 3, "banc_dos", "west"))]; p.box(20, 1, 5, 22, 5, 5, PC); p.box(25, 1, 5, 27, 5, 5, PC); [p.libre(a, 2, 4, N_("bouquet_mural")) for a in (21, 26)]; [p.set(a, 1, b, N_("tapis_rose")) for a in (23, 24) for b in (1, 2, 3, 4, 5, 6)]
    # la cuisine : aile gauche
    plancher(p, 5, 8, 13, 18, 7, poutres="z"); p.box(5, 0, 8, 13, 0, 18, "o:pave_clair"); k = p
    for a, e in ((5, "plan_travail"), (6, "evier"), (7, "plan_travail"), (8, "smoker"), (9, "plan_travail"), (10, "placard_mural")): p.set(a, 1, 18, N_(e, "north") if e != "smoker" else "smoker[facing=north,lit=true]") if e != "placard_mural" else p.set(a, 1, 18, "barrel[facing=north]")
    [p.set(a, 3, 18, N_("placard_mural")) for a in (7, 8, 9)]; p.set(9, 2, 18, N_("pain")) if 0 else None; [p.set(a, 1, 13, N_("table_nappe", "east")) for a in (7, 8, 9)]; p.set(7, 2, 13, N_("panier_osier")); p.set(9, 2, 13, N_("theiere")); [p.set(a, 1, b, N_("tabouret_turquoise")) for a in (7, 9) for b in (12, 14)]; [p.set(5, 1, b, "barrel[facing=up]") for b in (10, 11, 13)]; [p.set(5, 2, b, N_(e, "east")) for b, e in ((10, "panier_osier"), (13, "amphore"))]; p.set(12, 1, 18, N_("tonneau_ferre")); p.set(13, 1, 18, N_("trio_amphores")); [p.set(a, 6, 13, LPD) for a in (8,)]; [p.libre(a, 4, 8, N_("herbes", "south")) for a in (6, 8, 11)]; p.set(11, 1, 8, "barrel[facing=south]"); p.set(12, 1, 8, "barrel[facing=south]"); p.set(12, 2, 8, "barrel[facing=south]")
    # la reserve et la petite salle a manger : aile droite
    p.box(29, 0, 10, 36, 0, 18, "o:dallage_clair"); p.box(29, 8, 10, 36, 8, 18, DO); [p.box(a, 7, 10, a, 7, 18, f"{POU}[axis=z]") for a in (30, 33, 36)]; [p.set(a, 1, 14, N_("table_nappe", "east")) for a in (31, 32, 33)]; [p.set(a, 1, b, N_("chaise_turquoise", g)) for a in (31, 32, 33) for b, g in ((13, "south"), (15, "north"))]; p.set(32, 2, 14, VC); p.set(31, 2, 14, N_("chopes")); p.set(32, 6, 14, LPD); [p.box(a, 1, 18, a, 2, 18, N_("etagere_pots")) for a in (32, 33)]; [p.set(a, 1, 10, N_(e, "south")) for a, e in ((30, "tonneau_ferre"), (31, "caisse_croix"), (32, "caisse_croix"), (33, "tonneau_ferre"))]; p.set(31, 2, 10, N_("panier_osier", "south")); p.set(29, 1, 18, N_("vase_cerisier")); [p.libre(36, 3, b, N_("tenture_fleur_rose", "west")) for b in (17,)]
    # les chambres de la galerie : deux alcoves derriere des panneaux, une salle de bains, une chambre dans l'aile
    p.box(18, 8, 16, 18, 10, 21, "o:panneau_coulissant[facing=east]"); p.box(24, 8, 16, 24, 10, 21, "o:panneau_coulissant[facing=east]"); p.box(18, 8, 16, 24, 10, 16, "o:panneau_coulissant[facing=north]"); p.box(21, 8, 17, 21, 10, 21, "o:panneau_coulissant[facing=east]")
    for a0 in (19, 22): p.box(a0+(0 if a0 == 19 else 1), 8, 16, a0+(0 if a0 == 19 else 1), 10, 16, "air"); a = a0+(1 if a0 == 19 else 0); lit(p, a, 8, 20, "south", "pink"); p.set(a0+(0 if a0 == 19 else 1), 8, 21, N_("chevet")); p.set(a0+(0 if a0 == 19 else 1), 9, 21, LD); p.set(a, 8, 17, N_("coffre") if 0 else "@chest"); p.set(a, 10, 21, N_("rideau_rose"))
    p.set(26, 8, 21, N_("commode")); p.set(27, 8, 21, N_("commode")); p.set(26, 9, 21, VC); p.set(27, 9, 21, LD); p.box(25, 8, 18, 26, 8, 19, N_("tapis_rose")); lit(p, 27, 8, 18, "south", "cyan") if 0 else None; p.set(27, 8, 16, N_("fauteuil", "west")); [p.set(15, 8, b, e) for b, e in ((15, N_("etagere_livres", "east")), (16, N_("etagere_livres", "east")), (17, N_("fauteuil", "east")), (19, N_("amphore", "east")))]; [p.set(15, 9, b, N_("etagere_livres", "east")) for b in (15, 16)]; [p.set(a, 12, 15, LPD) for a in ()]
    [p.set(a, 13, b, LPD) for a, b in ((18, 17), (24, 17))]
    p.box(5, 7, 8, 13, 7, 18, "spruce_planks"); lit(p, 6, 8, 11, "west", "pink"); lit(p, 6, 8, 14, "west", "pink"); [p.set(5, 8, b, N_("chevet", "east")) for b in (10, 15)]; [p.set(5, 9, b, LD) for b in (10, 15)]; [p.set(a, 8, b, N_("tapis_"+("rose" if (a, b) in ((9, 12), (9, 13), (10, 12), (10, 13)) else "turquoise"))) for a in range(8, 12) for b in range(11, 15)]; p.set(12, 8, 8, N_("armoire", "south")); p.set(11, 8, 8, N_("armoire", "south")); p.set(9, 8, 18, N_("bureau")); p.set(9, 8, 17, N_("chaise_turquoise", "south")); p.set(9, 9, 18, N_("livre_ouvert")); p.set(13, 8, 18, VC); p.set(6, 8, 18, "@chest"); p.set(9, 11, 13, LPD); p.box(5, 11, 13, 13, 11, 13, f"{POU}[axis=x]") ; p.set(9, 10, 13, LPD)
    # l'escalier du clocher : il tourne le long des murs jusqu'a la cloche
    tour = [(36+i, 9) for i in range(5)]+[(41, 9+i) for i in range(5)]+[(41-i, 14) for i in range(5)]+[(36, 14-i) for i in range(5)]; y = 1
    for k in range(20):
        for t, (a, b) in enumerate(tour):
            if y > 22: break
            coin = t % 5 == 0; f_ = ("east", "south", "west", "north")[t//5]
            if (k, t) == (0, 0): continue
            p.set(a, y-coin, b, "spruce_planks" if coin else esc("spruce_planks", f_)); y >= 17 and p.box(a, y+1, b, a, min(26, y+4), b, "air"); y += 0 if coin else 1
        if y > 22: break
    p.box(37, 1, 11, 37, 21, 11, "air"); p.box(38, 1, 11, 39, 20, 12, f"{POU}[axis=y]") if 0 else None; [p.set(39, yy, 12, LPD) for yy in (6, 12, 18)]; [p.set(39, yy, 12, "chain[axis=y]") for yy in range(7, 22) if yy not in (6, 12, 18)]; p.set(38, 1, 12, N_("rouleau_corde"))
    habiller(p, 15, 6, 27, 21, 1, 8, 5, 5); habiller(p, 15, 13, 27, 21, 8, 2, 0, 4); habiller(p, 5, 8, 13, 18, 1, 5, 0, 3); habiller(p, 5, 8, 13, 18, 8, 5, 0, 3); habiller(p, 29, 10, 36, 18, 1, 5, 0, 3); habiller(p, 20, 1, 27, 4, 1, 5, 0, 0)
    for b, c in ((8, "rose"), (11, "turquoise")): q = F(p, "west", 15, 6, 27, 21); [(p.libre(a, 13, b, N_("grande_banniere_"+c, f)), p.libre(a, 11, b, N_("grande_banniere_bas_"+c, f))) for a, f in ((27, "west"),)]
    [(p.box(a, 8, b, a, 12, b, PC), p.set(a, 8, b, MO), p.set(a, 12, b, MO)) for a in (27,) for b in (6, 9)]; [p.libre(15, 9, b, N_(e, "east")) for b, e in ((8, "buste"), (10, "etagere_livres"))]
def habiller(p, a0, b0, a1, b1, y=1, haut=5, tentures=0, niches=4):
    """L'interieur d'une piece vide de a0..a1, b0..b1 : lambris au bas des murs, cimaise, niches, tentures et appliques la ou le mur est libre."""
    for f, L, g in (("south", a1-a0+1, lambda i: (a0+i, b0, 0, -1)), ("west", b1-b0+1, lambda i: (a1, b0+i, 1, 0)), ("north", a1-a0+1, lambda i: (a0+i, b1, 0, 1)), ("east", b1-b0+1, lambda i: (a0, b0+i, -1, 0))):
        for i in range(L):
            a, b, da, db = g(i); mur = lambda yy: "pierre_creme" in PAL[p.get(a+da, yy, b+db)] and "dalle" not in PAL[p.get(a+da, yy, b+db)] or "falaise" in PAL[p.get(a+da, yy, b+db)]
            if mur(y) and p.get(a, y, b) <= 1 and p.get(a, y+1, b) <= 1: p.set(a, y, b, N_("lambris", f)); mur(y+1) and p.set(a, y+1, b, N_("lambris_haut", f))
            if niches and i % niches == niches//2 and all(mur(y+k) and p.get(a, y+k, b) <= 1 for k in (2, 3)): p.set(a, y+2, b, N_("niche" if (i//niches) % 2 else "tenture_fleur", f))
            if tentures and i % tentures == tentures//2 and all(mur(y+k) and p.get(a, y+k, b) <= 1 for k in range(haut, haut+4)): p.set(a, y+haut+3, b, N_("grande_banniere_"+("rose" if (i//tentures) % 2 else "turquoise"), f)); p.set(a, y+haut+1, b, N_("grande_banniere_bas_"+("rose" if (i//tentures) % 2 else "turquoise"), f))
# ------------------------------------------------------------------ 2. les bains et leurs cascades
def arcade(q, L, y1, larg=5, pile=2, y0=1, ep=2, dep=0, clef=True):
    """Une file d'arches ouvertes sur des piles a base et chapiteau ; rend les positions des piles."""
    n = (L-pile-2*dep)//(larg+pile); reste = L-2*dep-(n*(larg+pile)+pile); a = dep+reste//2; q.box(0, y0, 0, L-1, y1+2, ep-1, PC); piles = [a]
    for i in range(n):
        d = cintre(larg); s_ = a+pile
        for k in range(larg):
            t = y1-d[k]; q.box(s_+k, y0, 0, s_+k, t, ep-1, "air")
            if d[k] > 0 and (k+1 < larg and d[k] > d[min(k+1, larg-1)] or k > 0 and d[k] > d[k-1]) or k in (0, larg-1): [q.set(s_+k, t, b, esc(PC, "west" if k < larg/2 else "east", True)) for b in range(ep)]
            q.box(s_+k, t+1, -1, s_+k, t+1, -1, PC)
        clef and q.set(s_+larg//2, y1+1, -2, N_("clef_voute")); a = s_+larg; piles.append(a)
    for a in piles:
        q.box(a, y0, -1, a+pile-1, y1-cintre(larg)[0]-1, -1, PC); q.box(a, y0, -1, a+pile-1, y0, -1, MO); q.box(a, y1-cintre(larg)[0], -1, a+pile-1, y1-cintre(larg)[0], -1, MO); [q.set(i, y0, -1, MO) for i in range(a, a+pile)]
    corniche(q, -1, L, y1+2); return piles
def eau_gradins(p, a0, a1, b, y, n):
    """L'eau descend vers la facade par n marches de pierre, un filet sur chacune."""
    for i in range(n):
        p.box(a0-1, 0, b-i, a1+1, y-i-1, b-i, PC); p.box(a0, y-i, b-i, a1, y-i, b-i, "water" if i == 0 else "water[level=8]"); [p.set(a, y-i, b-i, PC) for a in (a0-1, a1+1)]
    p.box(a0, 0, b-n, a1, max(1, y-n), b-n, "water[level=8]")
def bains(p):
    """D'apres l'image 2 : une galerie d'arches en L autour d'un bassin, une salle haute sur la terrasse. a 0..42, b 0..22."""
    p.box(-1, 1, -4, 43, 40, 24, "air")
    # le corps du fond : a 0..30, b 10..22 ; les arches ouvrent sur le bassin
    p.sol(0, 10, 30, 22, None, RG); p.box(0, 1, 10, 30, 12, 22, PC); p.box(1, 1, 12, 29, 10, 21, "air"); p.box(0, 0, 10, 30, 0, 22, PD); n = F(p, "north", 0, 10, 30, 22); arcade(n, 29, 9, 5, 2); p.box(1, 11, 12, 29, 11, 21, DO)
    # le pavillon d'angle : a 28..42, b 0..22
    p.sol(28, 0, 42, 22, None, RG); p.box(28, 1, 0, 42, 12, 22, PC); p.box(30, 1, 2, 40, 10, 21, "air"); p.box(28, 0, 0, 42, 0, 22, PD); p.box(29, 11, 1, 41, 11, 21, DO)
    for f, L in (("north", 15), ("east", 23), ("west", 10)): q = F(p, f, 28, 0, 42, 22) if f != "west" else F(p, "west", 28, 0, 42, 9); arcade(q, L, 9, {"north": 9, "east": 5, "west": 5}[f], 2)
    p.box(26, 1, 12, 32, 9, 20, "air"); [p.box(a, 1, b, a+1, 10, b+1, PC) for a in (28,) for b in (10, 20)]; croupe(p, 28, 0, 42, 22, 13); [corniche(q, -1, L, 12) for q, L in murs4(p, 28, 0, 42, 22)]
    # la terrasse et la salle haute
    p.box(0, 12, 10, 27, 12, 22, PD); q = F(p, "north", 0, 10, 27, 22); rail(p, 0, 10, 27, 10, 13, 5, True, 2); rail(p, 0, 11, 0, 21, 13, 5, False)
    corps_h = lambda a0, b0, a1, b1, h: (p.box(a0, 13, b0, a1, 12+h, b1, PC), p.box(a0+1, 13, b0+1, a1-1, 12+h, b1-1, "air"))
    corps_h(2, 14, 10, 22, 4); corps_h(20, 15, 27, 22, 4); corps_h(9, 13, 21, 22, 7); deux_pans(p, 2, 14, 9, 22, 17, "x", 1); p.box(1, 17, 14, 1, 17, 22, PC) if 0 else None; g = F(p, "west", 2, 14, 10, 22); [gradins_(g, 9, 17)]; deux_pans(p, 21, 15, 27, 22, 17, "x", 1)
    [p.box(27, 17+i, 15+i, 27, 17+i, 22-i, PC) for i in range(4)]; [p.set(27, 18+i, b, PC) for i in range(4) for b in (15+i, 22-i)] if 0 else None
    p2 = p.sub(0, 12, 0); h = F(p2, "north", 9, 13, 21, 22); deux_pans(p, 9, 14, 21, 22, 19, "z", 1); gradins_(h, 13, 8); k = F(p2, "south", 9, 13, 21, 22); gradins_(k, 13, 8); baie(h, 4, 8, 2, 9); [fenetre(h, a, 3, 1, 3) for a in (2, 10)]; [pilastre(h, a, 1, 6) for a in (0, 12)]; baie(k, 4, 8, 3, 8)
    l = F(p2, "north", 2, 14, 10, 22); [fenetre(l, a, 2, 1, 2) for a in (2, 5)]; r = F(p2, "north", 20, 15, 27, 22); fenetre(r, 3, 2, 1, 2); r.box(5, 1, 0, 5, 2, 0, "air"); porte(r, 5, 0, m="dark_oak") if 0 else None; [chevrons(F(p2, "north", *c), L, 4) for c, L in (((2, 14, 10, 22), 7), ((21, 15, 27, 22), 7))]; cheminee_(p, 4, 18, 17, 23)
    # le bassin, sa margelle, les chutes de la galerie
    for a in range(2, 28):
        for b in range(-2, 10):
            c = min(a-2, 27-a, b+2)
            if a+b < 1 or (27-a)+(b+2) < 1: continue
            p.box(a, -2, b, a, -1, b, "water"); p.set(a, 0, b, "air"); p.set(a, -3, b, "o:mosaique_turquoise" if (a//2+b//2) % 3 else "o:mosaique_creme"); x, z = p.at(a, b); H[x-X0, z-Z0] = p.y-3; T[x-X0, z-Z0] = pid("o:mosaique_turquoise"); c == 0 and p.set(a, -2, b, PD); WL[x-X0, z-Z0] = 0
    p.box(1, 1, 9, 27, 1, 9, "air"); p.box(1, 0, 9, 27, 0, 9, PC); p.box(1, 1, 10, 28, 1, 10, PC) ; n.box(0, 1, 0, 30, 1, 1, PC)
    for a in (9, 16, 23): eau_gradins(p, a, a+1, 11, 2, 2); p.set(a, 2, 12, "water"); p.set(a+1, 2, 12, "water"); p.box(a-1, 1, 12, a+2, 1, 13, PC); [p.set(i, 2, 12, PC) for i in (a-1, a+2)]; p.box(a-1, 2, 13, a+2, 2, 13, PC); [p.set(a-1+i, 3, 13, N_("buisson_rose" if i % 3 else "amphore")) for i in range(4)]
    [p.box(a, 1, 12, a, 1, 21, PD) if 0 else None for a in ()]; [p.set(a, 0, b, N_("lotus")) if 0 else p.libre(a, 0, b, "lily_pad" if (a+b) % 3 else N_("lotus")) for a, b in ((5, 1), (6, 3), (13, 6), (20, 1), (25, 5), (24, 6), (4, 6), (12, 0))]
    [p.box(a, -3, b, a, h_, b, (RG, RM, "o:falaise_claire")[(a+b) % 3]) for a, b, h_ in ((3, 7, 0), (4, 8, 1), (3, 8, 1), (26, 8, 0), (8, -1, -1), (9, 0, -1), (19, 4, -1), (26, 0, 0), (5, 7, -1))]
    # le devant : la margelle, les rambardes, l'escalier vers la gauche de l'image
    rail(p, 0, -3, 13, -3, 1, 6, True, 1); rail(p, 19, -3, 42, -3, 1, 6, True, 1); p.box(14, 0, -3, 18, 0, -3, "air"); p.box(14, -1, -3, 18, -1, -3, "water"); p.box(13, -9, -7, 19, 0, -4, RM); p.box(14, -1, -7, 18, 6, -4, "air"); p.box(14, -1, -7, 18, -1, -3, "water"); p.box(14, -7, -8, 18, -1, -8, "water[level=8]"); [p.box(a, -9, -8, a, h_, -8, (RM, RG)[a % 2]) for a, h_ in ((13, -1), (19, -2), (16, -5))]; [p.box(a, -9, -9, a, h_, -9, (RM, RG)[a % 2]) for a, h_ in ((13, -4), (18, -6), (19, -5))]
    # sous la galerie : bancs, niches, plantes, lampes
    for a in range(3, 28, 7): p.set(a, 9, 16, "chain[axis=y]"); p.set(a, 10, 16, "chain[axis=y]"); p.set(a, 8, 16, LPD)
    for a in range(2, 28, 5): p.box(a, 2, 22, a+2, 5, 22, CRO); [p.libre(i, 1, 21, N_("banc_pierre")) for i in range(a, a+3)]; p.libre(a+3, 1, 21, N_("amphore")); p.libre(a+4, 1, 21, N_("buisson_ely")); p.libre(a+3, 5, 21, LM)
    for a, b in ((4, 17), (11, 17), (18, 17), (25, 17)): p.set(a, 1, b, N_("table_basse_the")); [p.set(a+i, 1, b+j, N_("coussin")) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]; [p.libre(a+i, 1, b+j, N_("tapis_turquoise")) for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 1, 2)]
    # dans le pavillon : un bain chaud
    p.box(32, 0, 6, 38, 0, 14, "water"); p.box(32, -1, 6, 38, -1, 14, "o:mosaique_turquoise"); p.murs(31, 0, 5, 39, 0, 15, MO); [p.set(a, 0, b, "o:mosaique_creme") for a in (32, 38) for b in (6, 14)]; p.set(35, 0, 10, PC); p.set(35, 1, 10, N_("fontaine_jet")); [p.set(a, 8, b, LPD) for a in (32, 38) for b in (5, 15)]; [p.box(a, 9, b, a, 10, b, "chain[axis=y]") for a in (32, 38) for b in (5, 15)]; [p.libre(a, 1, b, N_(e)) for a, b, e in ((31, 3, "amphore"), (39, 3, "buisson_rose"), (31, 18, "caisse_fleurie"), (39, 18, "trio_amphores"), (34, 19, "banc_pierre"), (35, 19, "banc_pierre"), (36, 19, "banc_pierre"))]
    # l'escalier vers la salle haute, au fond a gauche ; la salle de repos
    for i in range(12): p.box(1, 1, 20-i if 0 else 21-i+0, 1, 1+i, 21-i, PC) if i < 9 else None
    for i in range(12): a = 2+i; p.box(a, 1, 21, a, i, 21, PC); p.set(a, 1+i, 21, esc(PD, "east")); p.box(a, 2+i, 21, a, 5+i, 21, "air"); p.libre(a, 1+i, 20, N_("rambarde")) if i else None
    p.box(9, 11, 21, 13, 12, 21, "air"); [p.set(2+i, 1+i, 21, esc(PD, "east")) for i in range(12)]; p.box(10, 13, 14, 20, 13, 21, "air"); p.box(14, 12, 14, 20, 12, 21, "o:dallage_clair"); p.box(10, 12, 14, 13, 12, 20, "o:dallage_clair"); p.box(8, 13, 20, 13, 13, 20, RAM); p.box(9, 13, 20, 9, 13, 20, PIL)
    p.box(10, 13, 16, 10, 15, 17, "air"); p.box(9, 13, 16, 9, 15, 17, "air"); p.box(20, 13, 18, 21, 15, 19, "air"); p.box(3, 12, 15, 9, 12, 19, "o:dallage_clair"); [p.set(a, 13, b, N_(e, g)) for a, b, e, g in ((3, 15, "armoire", "south"), (4, 15, "armoire", "south"), (3, 18, "caisse_fleurie", "east"), (6, 15, "commode", "south"), (3, 17, "vasque_louche", "east"))]; p.set(6, 14, 15, VC); p.set(15, 18, 17, N_("grand_lustre")); p.set(15, 19, 17, "chain[axis=y]"); p.box(9, 20, 17, 21, 20, 17, f"{POU}[axis=x]")
    [p.set(a, 13, b, N_("table_basse_the")) for a, b in ((12, 15), (17, 16))]; [p.set(a+i, 13, b+j, N_("coussin" if i else "coussin_rose")) for a, b in ((12, 15), (17, 16)) for i, j in ((1, 0), (-1, 0), (0, 1))]; [p.libre(a, 13, b, N_("tapis_"+("rose" if (a+b) % 5 == 0 else "turquoise"))) for a in range(11, 20) for b in range(14, 18)]; [p.libre(20, 13, b, N_("etagere_pots", "west")) for b in (15, 16)]; [p.set(a, 13, b, N_(e, g)) for a, b, e, g in ((26, 17, "banc_dos", "west"), (26, 18, "banc_dos", "west"), (23, 21, "amphore", "north"), (24, 21, "commode", "north"), (25, 21, "caisse_fleurie", "north"))]; p.box(21, 12, 16, 26, 12, 21, "o:dallage_clair"); habiller(p, 10, 14, 20, 21, 13, 5, 0, 4); habiller(p, 3, 15, 9, 21, 13, 5, 0, 3); habiller(p, 21, 16, 26, 21, 13, 5, 0, 3)
    # bannieres, plantes
    q = F(p, "north", 0, 10, 30, 22); banniere(q, 1, 9) if 0 else None; g3 = F(p, "west", 0, 10, 27, 22); baie(g3, 3, 7, 1, 7, "air"); [fenetre(g3, a, 3, 1, 3) for a in (1, 10)]; banniere(F(p, "north", 28, 0, 42, 22), 0, 9, b=-2); banniere(F(p, "north", 28, 0, 42, 22), 14, 9, b=-2); verdure(q, 0, 27, 12, .8, 4, .6, b=-2); verdure(q, 0, 27, 11, .4, 3, .6, b=-2); [q.libre(a, 6, -2, LM) for a in (8, 15, 22)]; [F(p, "north", 28, 0, 42, 22).libre(a, 6, -2, LM) for a in (7,)]; verdure(F(p, "west", 0, 10, 27, 22), 0, 12, 12, .7, 5, .4)
# ------------------------------------------------------------------ 3. la bibliotheque
def bibliotheque(p):
    """D'apres l'image 3 : la grande baie sous le pignon a gradins, deux ailes d'arches garnies de livres. a 0..54, b 0..26."""
    p.box(-1, 1, -3, 55, 40, 28, "air"); ETA = "bookshelf"
    corps(p, 19, 0, 34, 26, 15); corps(p, 34, 5, 53, 20, 10); corps(p, 2, 7, 19, 21, 8); n = F(p, "north", 19, 0, 34, 26); s = F(p, "south", 19, 0, 34, 26)
    # la nef
    deux_pans(p, 19, 1, 34, 25, 15, "z", 1); gradins_(n, 16, 16); gradins_(s, 16, 16); [n.box(a, 1, -1, a+1, 14, -1, PC) for a in (0, 14)]; [n.box(a, 1, -2, a+1, 12, -2, PC) for a in (0, 14)]; [(n.box(a, 1, -2, a+1, 1, -2, MO), n.box(a, 12, -2, a+1, 12, -2, MO), n.box(a, 13, -2, a+1, 13, -2, esc(PC, "south"))) for a in (0, 14)]
    baie(n, 4, 11, 8, 20, clef=False); [n.set(a, 22, -2, N_("clef_voute")) for a in ()]; [banniere(n, a, 12) for a in (2, 13)]; [banniere(n, a, 11, b=-3) for a in ()]
    baie(s, 5, 10, 8, 16, clef=False); [fenetre(s, a, 3, 2, 3) for a in (2, 12)]
    # la porte et son petit fronton
    p.box(23, 1, -2, 30, 6, -1, PC); q = n.sub(0, 0, -2); porte_(q, 7); p.box(25, 1, -1, 28, 5, 0, "air"); [q.box(7+(-1 if 0 else 0)+k, 1, 0, 7+k, 2, 0, "air") for k in ()]; q.box(4, 7, 0, 11, 7, 1, PC); q.box(5, 8, 0, 10, 8, 1, esc(PC, "south")) if 0 else None; corniche(q, 3, 12, 6); [q.set(a, 8, 0, PIL) for a in (4, 11)]; [q.set(a, 9, 0, LD) for a in (4, 11)]; [q.libre(a, 3, -2, LM) for a in (5, 10)]; q.box(5, 8, 0, 10, 8, 0, N_("jardiniere_rose")) if 0 else [q.set(a, 8, 0, N_("buisson_rose" if a % 2 else "buisson_ely")) for a in range(5, 11)]
    # l'aile droite, sous son toit a quatre pans
    p.box(34, 1, 6, 34, 9, 19, "air"); r = F(p, "north", 34, 5, 53, 20); croupe(p, 35, 5, 53, 20, 11); [corniche(q_, 0, L, 9) for q_, L in murs4(p, 35, 5, 53, 20)]
    for q_, L, A_2 in ((r, 20, (4, 12)), (F(p, "east", 34, 5, 53, 20), 16, (2, 9)), (F(p, "south", 34, 5, 53, 20), 20, (3, 11))): [baie(q_, a, a+4, 3, 7) for a in A_2]; [pilastre(q_, a, 1, 8) for a in ({0, L-1} if q_ is not r else {2, 10, 18, 19})]
    # l'aile gauche, deux toits en escalier
    p.box(19, 1, 8, 19, 7, 20, "air"); l = F(p, "north", 2, 7, 19, 21); deux_pans(p, 10, 7, 18, 21, 9, "x", 1); p.box(2, 8, 7, 9, 8, 21, "air"); p.box(2, 7, 7, 9, 7, 21, PC); deux_pans(p, 3, 7, 9, 21, 8, "x", 1); g = F(p, "west", 2, 7, 19, 21); gradins_(g, 15, 8); g2 = F(p, "west", 10, 7, 19, 21); gradins_(g2, 15, 10, False) if 0 else [p.box(10, 9+i, 7+i-1, 10, 10+i, 21-i+1, PC) for i in range(8)]; p.set(10, 18, 14, LD); chevrons(l, 17, 7); [baie(l, a, a+2, 2, 5) for a in (1, 5, 9, 13)]; d = F(p, "south", 2, 7, 19, 21); chevrons(d, 17, 7); [baie(d, a, a+2, 2, 5) for a in (2, 7, 12)]; baie(g, 6, 8, 2, 6)
    cheminee_(p, 6, 16, 9, 19); cheminee_(p, 37, 17, 11, 21); [p.box(a, 1, 0, a, 1, 0, RG) for a in ()]; interieur_bibliotheque(p)
    verdure(q, 4, 5, 7, 1, 4, 0, b=-1) if 0 else None; [[p.libre(a, y, -1, N_("verdure_a" if y > 3 else "verdure_b")) for y in range(3, 9)] for a in (22, 31)]; verdure(r, 1, 18, 10, .35, 3, .3, b=-2)
def interieur_bibliotheque(p):
    """La grande salle de lecture et sa galerie, les rayons des deux ailes, un coin de copiste, un atelier de cartes."""
    BS = "bookshelf"; p.box(20, 0, 1, 33, 0, 25, "o:dallage_clair")
    # la galerie haute, autour du vide
    p.box(20, 7, 1, 33, 7, 25, "spruce_planks"); p.box(23, 7, 1, 30, 7, 20, "air"); [p.box(a, 7, 1, a, 7, 20, f"{POU}[axis=z]") for a in (22, 31)]; p.box(22, 7, 21, 31, 7, 21, f"{POU}[axis=x]"); [p.box(a, 8, 2, a, 8, 20, N_("rambarde", "east")) for a in (22, 31)]; p.box(23, 8, 21, 30, 8, 21, RAM); [(p.set(a, 8, b, PIL), p.set(a, 9, b, LD), p.box(a, 1, b, a, 6, b, COL), p.set(a, 1, b, MO), p.set(a, 6, b, MO)) for a in (22, 31) for b in (3, 9, 15, 21)]; p.box(20, 7, 1, 33, 7, 1, "air"); p.box(20, 7, 1, 22, 7, 1, "spruce_planks"); p.box(31, 7, 1, 33, 7, 1, "spruce_planks"); [p.set(a, 8, 1, RAM) for a in ()]
    for a, f in ((20, "east"), (33, "west")):  # les murs de livres, avec des echelles
        for b in range(2, 25):
            if b % 6 == 3: p.box(a, 8, b, a, 13, b, PC); p.libre(a+(1 if a == 20 else -1), 11, b, LM.replace("north", f)); continue
            p.box(a, 8, b, a, 11, b, BS); p.set(a, 12, b, esc(DO, f, True).replace("facing="+f, "facing="+("west" if f == "east" else "east"))); b % 6 == 0 and p.box(a+(1 if a == 20 else -1), 8, b, a+(1 if a == 20 else -1), 11, b, f"ladder[facing={f}]")
    for b in (4, 10, 16, 22): p.box(20, 15, b, 33, 15, b, f"{POU}[axis=x]"); [p.set(a, 14, b, esc(DO, f, True)) for a, f in ((20, "west"), (33, "east"))]; p.box(26, 16, b, 27, 22, b, f"{POU}[axis=y]")
    for b in (7, 16): p.box(26, 13, b, 26, 20, b, "chain[axis=y]"); p.set(26, 12, b, N_("grand_lustre"))
    # le rez-de-chaussee : longues tables, tapis, bureau du bibliothecaire
    for a in range(24, 30):
        for b in range(1, 24): p.set(a, 1, b, N_("tapis_"+("creme" if a in (24, 29) else "turquoise"))) if a in (26, 27) or 0 else None
    for b in (5, 6, 7, 11, 12, 13):
        for a, g in ((24, "east"), (29, "west")): p.set(a, 1, b, N_("table_nappe", "north")); p.set(a-1, 1, b, N_("chaise_turquoise", "west")); p.set(a+1, 1, b, N_("chaise_turquoise", "east")) if p.get(a+1, 1, b) <= 1 else None; p.set(a, 2, b, N_("livre_ouvert") if b % 3 else LD)
    p.box(24, 1, 18, 29, 1, 18, N_("comptoir")); [p.set(a, 2, 18, e) for a, e in ((24, LD), (25, N_("livre_ouvert")), (27, VC), (29, N_("livre_ouvert")))]; [p.set(a, 1, 20, N_("fauteuil")) for a in (25, 28)]; [p.box(a, 1, 24, a, 5, 24, BS) for a in (21, 22, 23, 30, 31, 32)]; p.box(24, 1, 24, 29, 3, 24, BS); p.set(26, 4, 24, N_("statue_assise")); p.set(27, 4, 24, N_("amphore")); [p.libre(a, 5, 25, N_("tenture_fleur")) for a in (24, 29)]
    # l'escalier vers la galerie, contre le mur de droite, au fond
    for i in range(7): p.box(32, 1, 13+i, 33, i, 13+i, BS); p.box(32, 1+i, 13+i, 33, 1+i, 13+i, esc("spruce_planks", "south")); p.box(32, 2+i, 13+i, 33, 6+i, 13+i, "air") if i > 1 else None; p.set(31, 1+i, 13+i, N_("rambarde", "east")) if p.get(31, 1+i, 13+i) <= 1 else None
    p.box(32, 7, 11, 33, 7, 19, "air"); [p.box(32, 1+i, 13+i, 33, 1+i, 13+i, esc("spruce_planks", "south")) for i in range(7)]; p.box(32, 8, 10, 33, 8, 10, RAM); p.box(31, 8, 11, 31, 8, 19, N_("rambarde", "east")); p.box(32, 8, 20, 33, 9, 20, "air"); [p.box(33, 8 if b < 15 else 11, b, 33, 13, b, PC) for b in range(11, 20)]; PASSAGES.append((p.at(32, 11), p.y, p.at(32, 21), p.y+7))
    # l'aile droite : les rayons, visibles derriere les baies
    p.box(35, 0, 6, 52, 0, 19, "o:dallage_clair"); p.box(35, 9, 6, 52, 9, 19, DO); [p.box(a, 8, 6, a, 8, 19, f"{POU}[axis=z]") for a in range(37, 53, 4)]
    for a0 in (38, 46): [p.box(a, 1, 8, a, 5, 8, BS) for a in range(a0, a0+5)]; [p.box(a, 1, 16, a, 5, 16, BS) for a in range(a0, a0+5)]; p.box(a0, 6, 8, a0+4, 6, 8, dal(DO)); p.box(a0, 6, 16, a0+4, 6, 16, dal(DO))
    [p.box(50, 1, b, 50, 5, b, BS) for b in (10, 11, 13, 14)] ; [p.set(a, 1, 12, N_("table_nappe", "east")) for a in (40, 41, 42, 43)]; [p.set(a, 1, b, N_("chaise_turquoise", g)) for a in (40, 41, 42, 43) for b, g in ((11, "south"), (13, "north"))]; [p.set(a, 2, 12, e) for a, e in ((40, N_("livre_ouvert")), (41, LD), (43, N_("livre_ouvert")))]; [p.set(a, 7, 12, LPD) for a in (41, 47)]; p.set(47, 1, 12, N_("globe")) if os.path.exists("src/main/resources/assets/onepiecemod/blockstates/globe.json") else p.set(47, 1, 12, N_("amphore")); [p.set(a, 1, b, N_(e, g)) for a, b, e, g in ((52, 7, "vase_cerisier", "west"), (52, 18, "amphore", "west"), (52, 12, "fauteuil", "west"), (36, 7, "caisse_fleurie", "south"), (36, 18, "vase_cerisier", "north"))]
    # l'aile gauche : le copiste et ses alcoves
    p.box(3, 0, 8, 18, 0, 20, "o:dallage_clair"); p.box(11, 8, 8, 18, 8, 20, DO); [p.box(a, 7, 8, a, 7, 20, f"{POU}[axis=z]") for a in range(4, 19, 4)]
    for b in (12, 16): [p.box(a, 1, b, a, 4, b, BS) for a in (5, 6, 7, 11, 12, 13)]; p.box(5, 5, b, 7, 5, b, dal(DO)); p.box(11, 5, b, 13, 5, b, dal(DO))
    for a in (4, 8, 12): p.set(a, 1, 9, N_("bureau", "south")); p.set(a, 1, 10, N_("chaise_turquoise", "north")); p.set(a, 2, 9, N_("livre_ouvert", "south")); p.set(a+1, 1, 9, N_("chevet", "south")); p.set(a+1, 2, 9, LD)
    [p.set(a, 1, 14, N_(e)) for a, e in ((5, "coussin"), (6, "table_basse_the"), (7, "coussin_rose"), (12, "table_basse_the"), (11, "coussin"), (13, "coussin"))]; [p.set(a, 1, 19, N_(e)) for a, e in ((4, "amphore"), (9, "etabli"), (10, "plan_travail"), (15, "commode"), (17, "vase_cerisier"))]; p.set(10, 2, 19, N_("livre_ouvert")); p.set(15, 2, 19, LD); [p.set(a, 6, 14, LPD) for a in (6, 12, 16)]
    habiller(p, 20, 1, 33, 25, 1, 9, 4, 5); habiller(p, 35, 6, 52, 19, 1, 5, 0, 4); habiller(p, 3, 8, 18, 20, 1, 5, 0, 4)
# ------------------------------------------------------------------ les maisons de la rue : trois dessins differents
def meubler_(p, cases, etages, theme, w, d):
    """Le mobilier vient de la bibliotheque de pieces ; on recommence tant que l'escalier ne trouve pas sa place."""
    q = p.rect(0, 0, w-1, d-1); V0 = V[q].copy(); st = dict(INT.STATS)
    for essai in range(14):
        R.bit_generator.state = np.random.default_rng(abs(p.x*31+p.z)*100+essai).bit_generator.state; V[q] = V0; INT.STATS.clear(); INT.STATS.update(st); INT.meubler(p, set(cases), [(5*k, set(c)) for k, c in etages], ELY, sol="o:dallage_clair", h=5, theme=theme)
        if INT.STATS.get("sans escalier", 0) == st.get("sans escalier", 0): break
def colombage(q, L, y0, y1, pas=3):
    """Un etage a pans de bois : poteaux et traverses en saillie sur l'enduit creme."""
    q.box(0, y0, 0, L-1, y1, 0, "o:crepi_blanc"); [q.box(a, y0, 0, a, y1, 0, f"{POU}[axis=y]") for a in list(range(0, L, pas))+[L-1]]; [q.box(0, y, 0, L-1, y, 0, f"{POU}[axis=x]") for y in (y0, y1)]
def lucarne(p, a, b, y):
    """Une lucarne de trois de large sur le pan du toit, face au nord : murets creme, fenetre haute, bac a fleurs, petit toit a deux pentes qui se perd dans le grand."""
    p.box(a-1, y+1, b, a+1, y+2, b, PC); p.box(a, y+1, b, a, y+2, b, CRO); [p.set(i, y+2, b+1, PC) for i in (a-1, a+1)]; p.libre(a, y+1, b-1, N_("jardiniere_rose")); [p.libre(i, y+1, b-1, esc(MO, "south", True)) for i in (a-1, a+1)] if 0 else None
    for q in range(b-1, b+5): [p.libre(a+i, y+3-abs(i)+1, q, esc(TT, "east" if i < 0 else "west")) for i in (-2, -1, 1, 2) if abs(i) < 2 or q < b+1]; q >= b and p.libre(a, y+3, q, PC if q == b else TT); p.libre(a, y+4, q, N_("faitiere", "east"))
def maison_haute(p, theme=4):
    """Etroite et haute : un rez-de-chaussee de pierre, deux etages de bois en encorbellement, un balcon, un pignon a grande croupe."""
    w, d = 9, 11; p.sol(0, 0, w-1, d-1, None, RG); p.box(-2, 1, -3, w+1, 26, d+2, "air"); p.murs(0, 1, 0, w-1, 15, d-1, PC); p.murs(0, 1, 0, w-1, 1, d-1, RG)
    for k in (1, 2): p.box(0, 5*k, 0, w-1, 5*k, d-1, "spruce_planks")
    p.box(0, 15, 0, w-1, 15, d-1, DO)
    W4 = murs4(p, 0, 0, w-1, d-1); [colombage(q, L, 6, 14, 2 if L < 10 else 5) for q, L in W4]; [q.box(0, 10, 0, L-1, 10, 0, f"{POU}[axis=x]") for q, L in W4]; n, s = W4[0][0], W4[2][0]
    for q, L in W4: corniche(q, -1, L, 5); [q.libre(a, 4, -1, N_("console_pierre")) for a in (1, L-2)]
    # la porte sous son auvent, une vitrine, le balcon du premier
    p.box(2, 1, 0, 3, 2, 0, "air"); [p.set(2+i, 1+j, 0, f"o:ely_door[facing=south,half={k},hinge={h_},open=false]") for i, h_ in ((0, "left"), (1, "right")) for j, k in ((0, "lower"), (1, "upper"))]; p.box(2, 3, 0, 3, 3, 0, "air"); [n.box(a, 1, -1, a, 3, -1, PC) for a in (1, 4)]; n.box(1, 4, -1, 4, 4, -1, esc(MO, "south", True)); fenetre(n, 6, 2, 1, 2, bac=True); n.libre(5, 3, -1, LM)
    p.box(1, 6, -2, 7, 6, -1, "air"); p.box(1, 5, -2, 7, 5, -1, "dark_oak_planks"); [p.set(a, 4, -1, esc(DO, "south", True)) for a in (2, 6)]; p.box(1, 6, -2, 7, 6, -2, RAM); [p.set(a, 6, -1, N_("rambarde", "east")) for a in (1, 7)]; [p.set(a, 6, -2, PIL) for a in (1, 7)]; [p.set(a, 7, -2, LD) for a in (1, 7)]; p.box(4, 6, 0, 4, 7, 0, "air"); p.box(3, 6, 0, 3, 7, 0, CRO); p.box(5, 6, 0, 5, 7, 0, CRO); p.set(4, 6, 0, "dark_oak_door[facing=south,half=lower,hinge=left,open=false]"); p.set(4, 7, 0, "dark_oak_door[facing=south,half=upper,hinge=left,open=false]"); [p.libre(a, 6, -1, N_("caisse_fleurie")) for a in (2, 6)]
    [q.box(a, y, 0, a+(1 if L < 10 else 2)-1, y+1, 0, CRO) for q, L in W4[1:] for y in (7, 12) for a in ((3, 5) if L < 10 else (2, 7))]; [q.box(a, 2, 0, a+1, 3, 0, CRO) for q, L in W4[1:] for a in ((3,) if L < 10 else (6,))]; n.box(3, 12, 0, 5, 13, 0, CRO); [n.libre(a, 11, -1, N_("jardiniere_rose")) for a in (3, 4, 5)]; [n.libre(a, y, -1, N_("volet")) for a in (2, 6) for y in (12, 13)]
    # le toit : deux pans raides qui debordent, un pignon de bois
    f = deux_pans(p, 0, -1, w-1, d, 15, "z", 1); [(n_.box(a, 16, 0, w-1-a, 15+a, 0, "o:crepi_blanc")) for n_ in (n, s) for a in range(1, 5)]; [n_.box(4, 16, 0, 4, 19, 0, f"{POU}[axis=y]") for n_ in (n, s)]; [n_.libre(4, 17, -1, N_("tenture_fleur")) for n_ in (n,)]; [p.set(4, f+1, b, N_("balustre_or")) for b in (-1, d)]; [chevrons(q, L, 14) for q, L in (W4[1], W4[3])]; cheminee_(p, 6, 7, 16, 21); verdure(n, 5, 8, 4, .7, 3, .5); verdure(W4[1][0], 0, d-1, 4, .5, 3, .4)
    c = {(a, b) for a in range(1, w-1) for b in range(1, d-1)}; meubler_(p, c, [(1, c), (2, c)], theme, w, d)
def echoppe_longue(p, theme=1):
    """Basse et large : une vitrine en arc sous un store raye, un toit a quatre pans perce d'une lucarne."""
    w, d = 15, 10; p.sol(0, 0, w-1, d-1, None, RG); p.box(-2, 1, -4, w+1, 18, d+2, "air"); p.murs(0, 1, 0, w-1, 5, d-1, PC); p.murs(0, 1, 0, w-1, 1, d-1, RG); p.box(1, 5, 1, w-2, 5, d-2, DO); [p.box(a, 4, 1, a, 4, d-2, f"{POU}[axis=z]") for a in (4, 9)] if 0 else None
    W4 = murs4(p, 0, 0, w-1, d-1); n = W4[0][0]; [pilastre(q, a, 1, 4) for q, L in W4 for a in (0, L-1)]; pilastre(n, 6, 1, 4); [q.box(1, 5, 0, L-2, 5, 0, "o:frise_turquoise") for q, L in W4]
    baie(n, 8, 12, 2, 4, clef=False); [n.set(a, 1, -1, N_("presentoir_pomme" if a % 2 else "caisse_fleurie")) for a in range(8, 13)]; [n.box(a, 5, -1-i, a, 5, -1-i, "air") for a in range(7, 14) for i in range(3)]; [n.set(a, 5-(i > 0), -1-i, ("red_wool" if a % 2 else "white_wool") if 0 else N_("store_raye")) for a in range(7, 14) for i in range(2)]
    p.box(2, 1, 0, 3, 2, 0, "air"); [p.set(2+i, 1+j, 0, f"o:ely_door[facing=south,half={k},hinge={h_},open=false]") for i, h_ in ((0, "left"), (1, "right")) for j, k in ((0, "lower"), (1, "upper"))]; p.box(2, 3, 0, 3, 3, 0, "air"); [n.box(a, 1, -1, a, 3, -1, PC) for a in (1, 4)]; n.box(1, 4, -1, 4, 4, -1, PC); n.set(2, 3, -1, esc(PC, "west", True)); n.set(3, 3, -1, esc(PC, "east", True)); [fenetre(q, a, 2, 2, 2, volets=True) for q, L in W4[1:] for a in ((4,) if L < 12 else (3, 9))]; n.libre(5, 3, -1, LM); n.libre(5, 4, -2, N_("enseigne_potion")); n.libre(5, 1, -1, N_("trio_amphores"))
    croupe(p, 0, 0, w-1, d-1, 6, 1, None); lucarne(p, 10, 1, 7); lucarne(p, 4, 1, 7); cheminee_(p, 11, 6, 6, 13); c = {(a, b) for a in range(1, w-1) for b in range(1, d-1)}; meubler_(p, c, [], theme, w, d); verdure(W4[3][0], 0, d-1, 4, .5, 3, .5)
def maison_tour(p, theme=4):
    """Une maison d'angle : un corps a deux etages, une tourelle plus haute au coin, une galerie de bois sur le cote."""
    w, d = 13, 11; p.sol(0, 0, w-1, d-1, None, RG); p.box(-2, 1, -3, w+2, 26, d+2, "air"); p.murs(0, 1, 0, w-1, 10, d-1, PC); p.murs(0, 1, 0, w-1, 1, d-1, RG); p.box(0, 5, 0, w-1, 5, d-1, "spruce_planks"); p.box(0, 10, 0, w-1, 10, d-1, DO); W4 = murs4(p, 0, 0, w-1, d-1); n = W4[0][0]
    [q.box(0, 5, 0, L-1, 5, 0, "o:frise_grecque") for q, L in W4]; [corniche(q, -1, L, 9) for q, L in W4]; f = deux_pans(p, 0, 0, w-1, d-1, 11, "x", 1); g = W4[3][0]; gradins_(g, d, 10); e = W4[1][0]; gradins_(e, d, 10, False)
    # la tourelle : a 8..13, b -2..3
    p.sol(8, -2, 13, 3, None, RG); p.box(8, 1, -2, 13, 17, 3, PC); p.box(9, 1, -1, 12, 16, 2, "air"); T4 = murs4(p, 8, -2, 13, 3); p.box(8, 5, -2, 13, 5, 3, "spruce_planks"); p.box(8, 10, -2, 13, 10, 3, "spruce_planks"); p.box(8, 17, -2, 13, 17, 3, DO); p.murs(8, 1, -2, 13, 1, 3, RG)
    for i, (q, L) in enumerate(T4): corniche(q, -1, L, 11); corniche(q, -1, L, 16) if 0 else None; q.box(1, 13, 0, 4, 15, 0, CRO); [q.box(a, 12, -1, a, 16, -1, PC) for a in (0, 5)]; q.box(0, 5, 0, 5, 5, 0, "o:frise_turquoise") if i in (0, 1) else None
    fenetre(T4[0][0], 2, 2, 2, 2, bac=True); fenetre(T4[0][0], 2, 7, 2, 2, bac=True); fenetre(T4[1][0], 2, 7, 2, 2); fenetre(T4[1][0], 2, 2, 2, 2); croupe(p, 8, -2, 13, 3, 18, 1); p.box(9, 1, 2, 11, 4, 3, "air"); p.box(9, 6, 2, 11, 9, 3, "air"); p.box(9, 11, 2, 12, 15, 2, "air")
    # la porte et sa treille
    p.box(3, 1, 0, 4, 2, 0, "air"); [p.set(3+i, 1+j, 0, f"o:ely_door[facing=south,half={k},hinge={h_},open=false]") for i, h_ in ((0, "left"), (1, "right")) for j, k in ((0, "lower"), (1, "upper"))]; p.box(3, 3, 0, 4, 3, 0, "air"); [n.box(a, 1, -1, a, 4, -1, COL) for a in (2, 5)]; [n.set(a, y, -1, MO) for a in (2, 5) for y in (1, 4)]; [p.box(a, 5, -2, a, 5, -1, f"{POU}[axis=z]") for a in (1, 2, 3, 4, 5, 6)]; p.box(0, 5, -2, 7, 5, -2, f"{POU}[axis=x]"); [n.libre(a, 4, -2, N_("glycine_cascade")) for a in (1, 3, 4, 6)]; [n.libre(a, 6, -1, N_("buisson_ely" if a % 2 else "buisson_rose")) for a in range(1, 7)]; n.libre(1, 3, -1, LM); n.libre(6, 1, -1, N_("caisse_fleurie"))
    [fenetre(n, a, 7, 1, 2) for a in (2, 5)]; [fenetre(q, a, y, 2, 2, volets=True) for q, L in W4[1:] for y in (2, 7) for a in ((4,) if q is g else (6,) if q is e else (2, 8))]; verdure(g, 0, d-1, 8, .6, 5, .4); c = {(a, b) for a in range(1, w-1) for b in range(1, d-1)}-{(a, b) for a in range(7, 14) for b in range(0, 4)}; meubler_(p, c, [(1, c)], theme, w, d)
# ------------------------------------------------------------------ la place, la rue, les jardins
def pave(m, *mats): i, k = np.nonzero(m); T[i, k] = np.array([pid(q) for q in mats])[(rnd[i, k]*len(mats)).astype(int)]; U[i, k] = pid(RG); USED[m] = True
def chemin_(pts, w=2.6, mats=("o:pave_gris", "o:pave_clair", "gravel", "o:pave_gris", "grass_block"), bord=True):
    """Un chemin irregulier qui epouse le sol : le terrain est lisse en long, pas en travers."""
    P_ = np.array(pts, float); q = np.linspace(0, len(P_)-1, 40*len(P_)); c = np.stack([np.interp(q, range(len(P_)), P_[:, i]) for i in range(2)], 1); d = np.full((N, N), 99.); w_ = w*(1+.25*noise(X/7, Z/7, 1290))
    for x, z in c: s = (slice(max(0, int(x)-9-X0), max(0, int(x)+10-X0)), slice(max(0, int(z)-9-Z0), max(0, int(z)+10-Z0))); d[s] = np.minimum(d[s], np.hypot(X[s]-x, Z[s]-z))
    m = (d < w_) & ~USED & (WL == 0) & (H >= 63); h = nd.gaussian_filter(H.astype(float), 2.2); H[m] = np.rint(h[m]).astype(np.int16); i, k = np.nonzero(m); V[i, k] = np.where((np.arange(NY) > (H[i, k]-Y0)[:, None]), 0, V[i, k]); pave(m, *mats)
    if bord:
        b = (d >= w_) & (d < w_+1.4) & ~USED & (WL == 0) & (H >= 63) & (rnd < .16); i, k = np.nonzero(b); V[i, k, H[i, k]+1-Y0] = np.array([pid(n) for n in ("o:buisson_rose[facing=north]", "o:buisson_ely[facing=east]", "o:falaise_moussue_dalle[type=bottom]", "o:buisson_blanc[facing=north]")])[(rnd[i, k]*400).astype(int) % 4]; USED[b] = True
def fontaine_place(p):
    """Le bassin octogonal de la place, la fontaine a etages au milieu."""
    for a in range(-5, 6):
        for b in range(-5, 6):
            k = max(abs(a), abs(b), (abs(a)+abs(b))*.72)
            if k <= 5: p.set(a, 0, b, "o:mosaique_turquoise"); r = k > 4; p.set(a, 1, b, MO if r else "water"); x, z = p.at(a, b); USED[x-X0, z-Z0] = True
    p.set(0, 1, 0, PC); p.set(0, 2, 0, N_("fontaine_etages")); [p.set(a, 2, b, LD) for a, b in ((5, 0), (-5, 0), (0, 5), (0, -5))]; [p.set(a, 1, b, PC) for a, b in ((5, 0), (-5, 0), (0, 5), (0, -5))]
def parterre(x0, z0, x1, z1):
    """Un parterre borde de pierre, plein de fleurs."""
    for x in range(x0, x1+1):
        for z in range(z0, z1+1):
            i, k = I(x, z); bord = x in (x0, x1) or z in (z0, z1); T[i, k] = pid(PC if bord else "grass_block"); y = int(H[i, k])+1-Y0
            if V[i, k, y] <= 1: V[i, k, y] = pid("o:pierre_creme_dalle[type=bottom]" if bord else pick("o:buisson_rose[facing=north]", "o:buisson_blanc[facing=east]", "o:buisson_ely[facing=north]", "o:lavande", "o:bruyere", "fern"))
def place():
    d = np.hypot(X-612, (Z-24)*1.08)*(1+.05*noise(X/9, Z/9, 1291)); m = (d < 17.5) & (WL == 0); H[m] = 66; i, k = np.nonzero(m); V[i, k] = 0; pave(m, "o:pave_gris", "o:pave_gris", "o:pave_clair", PD)
    a = np.arctan2(Z-24, X-612); r = np.hypot(X-612, Z-24); pet = (r > 6.4) & (r < 9.6+1.8*np.cos(8*a)); T[pet] = pid("o:mosaique_turquoise"); q = (r > 6.4) & (r < 8.2+1.4*np.cos(8*a)); T[q] = pid("o:mosaique_creme"); q = np.abs(r-13.2) < .55; T[q] = pid("o:mosaique_creme"); q = m & (d > 16.4); T[q] = pid(PC)
    fontaine_place(P(612, 66, 24)); p = P(612, 66, 24)
    for t in (.4, 2.0, 3.8, 5.3): x, z = 12.6*np.cos(t), 12.6*np.sin(t); x, z = int(round(x)), int(round(z)); f = ("west" if x > 0 else "east") if abs(x) > abs(z) else ("north" if z > 0 else "south"); [p.libre(x+(i if f in ("north", "south") else 0), 1, z+(0 if f in ("north", "south") else i), N_("banc_dos", f)) for i in (0, 1)]
    for t, e in ((.05, "trio_amphores"), (1.2, "caisse_fleurie"), (2.7, "grand_brasero"), (4.6, "amphore")): p.libre(int(14.6*np.cos(t)), 1, int(14.6*np.sin(t)), N_(e))
    for t in (.9, 2.35, 4.2, 5.7): x, z = int(round(14.5*np.cos(t))), int(round(14.5*np.sin(t))); [p.set(x+i, 1, z+j, MO if abs(i)+abs(j) == 2 else PC) for i in (-1, 0, 1) for j in (-1, 0, 1)]; p.set(x, 1, z, "grass_block"); arbre_ici(("oli_adulte", "oli_rond", "oli_jeune2", "oli_double")[int(t*.8) % 4], 612+x, 24+z, 68)
    for t in np.linspace(.2, 6.1, 7): x, z = int(round(16.6*np.cos(t))), int(round(16.6*np.sin(t))); p.get(x, 1, z) <= 1 and (p.set(x, 1, z, PIL), p.set(x, 2, z, LD))
def rue():
    """La rue de la terrasse : trottoir, caniveau d'eau vive, jardinets, un passage couvert."""
    terrasse(564, -22, 581, 32, 74, PAV, "e", 7, "e"); p = P(564, 74, 0)
    for z in range(-20, 31): T[565-X0, z-Z0] = pid(PC); T[567-X0, z-Z0] = pid(PC); V[566-X0, z-Z0, 74-Y0] = 2; V[566-X0, z-Z0, 73-Y0] = pid(PC); z % 9 in (0, 1) and V.__setitem__((566-X0, z-Z0, 74-Y0), pid(PD))
    parterre(575, -14, 579, -4); arbre_ici("cer_vase", 577, -9); parterre(575, 12, 579, 22); arbre_ici("era_jeune", 577, 17); [p.libre(a, 1, z, N_("banc_dos", "west")) for a, z in ((10, -10), (10, -9), (10, 16), (10, 17))]
    [p.libre(a, 1, z, N_(e, "east")) for a, z, e in ((15, -18, "trio_amphores"), (16, 3, "table_basse_the"), (15, 3, "coussin"), (16, 4, "coussin_rose"), (15, 8, "grand_brasero"), (14, 27, "caisse_fleurie"), (15, 28, "statue_assise"))]
    # la porte sud : un passage couvert, au pied de l'escalier du jardin
    q = P(566, 74, 28); q.box(1, 1, 0, 11, 10, 3, "air"); [q.box(a, 1, 0, a+1, 7, 3, PC) for a in (1, 10)]; q.box(1, 6, 0, 11, 8, 3, PC); [arcade(F(q, f, 1, 0, 11, 3), 11, 5, 7, 2, clef=False) if 0 else None for f in ()]
    for f in ("north", "south"): w = F(q, f, 1, 0, 11, 3); w.box(2, 1, 0, 8, 6, 1, "air"); [w.box(2+i, 7-c, 0, 2+i, 7-c, 1, esc(PC, "west" if i < 3 else "east", True)) for i, c in ((0, 2), (1, 1), (5, 1), (6, 2))]; w.box(2, 6, 0, 2, 6, 1, PC); w.box(8, 6, 0, 8, 6, 1, PC); w.box(3, 7, 0, 7, 7, 1, PC); [w.box(a, 1, -1, a+1, 7, -1, PC) for a in (0, 9)]; [w.box(a, y, -1, a+1, y, -1, MO) for a in (0, 9) for y in (1, 7)]; w.libre(5, 7, -1, N_("clef_voute")); corniche(w, -1, 11, 8); w.libre(1, 5, -2, LM); w.libre(9, 5, -2, LM); verdure(w, 1, 9, 8, .5, 2, .6, b=-2)
    croupe(q, 1, 0, 11, 3, 9, 1); q.set(6, 6, 1, LPD); q.set(6, 7, 1, "o:pierre_creme")
    # la vie de la rue : etals, panneaux, carillons, lampadaires
    s_etal(P(573, 74, 4, 1)); [p.libre(a, 1, z, N_(e, f)) for a, z, e, f in ((9, 0, "caisse_croix", "north"), (9, 1, "panier_osier", "north"), (8, 25, "pot_fleuri", "north"), (3, -20, "tonneau_ferre", "east"), (3, 9, "amphore", "east"), (3, 25, "caisse_fleurie", "east"), (16, -20, "encensoir", "west"))]
    for z in (-1, 9, 26): potence(None, 573, z, "west")
def jardin_sec(x0, z0, x1, z1):
    """Un jardin de pierre : le gravier ratisse, trois ilots de mousse, des rochers, un petit pin."""
    for x in range(x0-1, x1+2):
        for z in range(z0-1, z1+2): i, k = I(x, z); bord = x in (x0-1, x1+1) or z in (z0-1, z1+1); T[i, k] = pid("o:roche_dallee" if bord else "o:gravier_ratisse")
    for a, b, r in ((2, 3, 1.9), (6, 7, 1.5), (7, 2, 1.1)):
        for x in range(x0, x1+1):
            for z in range(z0, z1+1): np.hypot(x-x0-a, z-z0-b) < r and T.__setitem__(I(x, z), pid("o:mousse_sol"))
    y = int(H[I(x0+4, z0+4)])+1; arbre_ici("pin_compact", x0+2, z0+3, y, 0)
    for a, b, n in ((6, 7, "gros_rocher_moussu"), (7, 6, "rocher_ely"), (5, 8, "rocher_moussu"), (7, 2, "gros_rocher"), (8, 2, "cailloux_ely"), (6, 2, "rocher_ely")): i, k = I(x0+a, z0+b); V[i, k, y-Y0] <= 1 and V.__setitem__((i, k, y-Y0), pid("o:"+n))
    P(x0+8, y-1, z1, 0).set(0, 1, 0, N_("lanterne_pierre")); P(x0+8, y-1, z1, 0).set(0, 2, 0, N_("lanterne_pierre_haut"))
def etang(x, z, a, b):
    """Un etang de jardin : l'eau au ras du gazon, des lotus, des pierres et des joncs autour."""
    y = int(H[I(x, z)])
    for u in range(-7, 8):
        for v in range(-7, 8):
            i, k = I(x+u, z+v); d = np.hypot(u/a, v/b)*(1+.10*np.sin(np.arctan2(v, u)*3+1)); w = rnd[i, k]
            if d < 1: V[i, k, y-1-Y0:y+1-Y0] = 2; V[i, k, y-2-Y0] = pid("o:galets_ely"); T[i, k] = pid("water"); d < .82 and w < .30 and V.__setitem__((i, k, y+1-Y0), pid("o:"+("lotus_ely", "nenuphars_ely", "nenuphars_ely", "lotus_bouton")[int(w*13) % 4]))
            elif d < 1.32: T[i, k] = pid("o:mousse_sol" if w < .5 else "o:galets_ely"); V[i, k, y+1-Y0] <= 1 and w > .36 and V.__setitem__((i, k, y+1-Y0), pid("o:"+("rocher_moussu", "roseau_ely", "fougere_ely", "rocher_ely", "lys_ely", "azalee_pale")[int(w*97) % 6]))
def treille_(x0, x1, z0, z1):
    """Une allee couverte de glycine : piliers creme, poutres, un toit de feuilles troue et des grappes dessous."""
    y = int(H[I(x0, z0)])
    for z in range(z0, z1+1, 5):
        for x in (x0-1, x1+1): p = P(x, y, z); p.box(0, 1, 0, 0, 4, 0, PC); p.set(0, 1, 0, MO); p.set(0, 4, 0, MO)
        P(0, y, z).box(x0-2, 5, 0, x1+2, 5, 0, f"{POU}[axis=x]")
    for x in (x0-1, x1+1): P(x, y, 0).box(0, 5, z0-1, 0, 5, z1+1, f"{POU}[axis=z]")
    for x in range(x0-1, x1+2):
        for z in range(z0-1, z1+2):
            i, k = I(x, z); w = rnd[i, k]; c = V[i, k]
            if c[y+5-Y0] <= 1 and (x-x0) % 2 == 0: c[y+5-Y0] = pid("spruce_slab[type=top]")
            if w < .62: c[y+6-Y0] = pid("o:haie_ely")
            if c[y+4-Y0] <= 1 and .25 < w < .80 and x0 <= x <= x1: c[y+4-Y0] = pid("o:glycine_libre")
def haies_():
    """Des haies basses le long du parapet, coupees d'ouvertures."""
    y = 84-Y0
    for z in list(range(63, 70))+list(range(75, 80)): i, k = I(583, z); V[i, k, y] <= 1 and V.__setitem__((i, k, y), pid("o:haie_ely"))
    for x in range(570, 583): i, k = I(x, 93); x % 6 and V[i, k, y] <= 1 and V.__setitem__((i, k, y), pid("o:haie_ely"))
    arbre_ici("era_jeune", 566, 80)
def jardin_haut(p0=None):
    terrasse(559, 46, 584, 94, 83, ("grass_block", "grass_block", "moss_block"), "ne", 7, "ne"); m = ((np.abs(Z-72) < 4) & (X >= 559) & (X <= 580) | (np.abs(X-573) < 3) & (Z >= 46) & (Z <= 72) | (np.hypot(X-574, Z-72) < 7)); m &= (H == 83); pave(m, "o:pave_clair", "o:pave_gris", PD); [T.__setitem__((slice(559-X0, 585-X0), z-Z0), pid(PC)) for z in (46,)]
    arbre_ici("cer_grand", 579, 84); parterre(562, 61, 567, 64); jardin_sec(561, 48, 569, 58); etang(571, 87, 4.4, 3.6); treille_(571, 575, 47, 62); haies_(); parterre(578, 52, 582, 60); q = P(574, 83, 72); q.set(0, 1, 0, N_("fontaine_jet")); [q.set(a, 1, b, MO) for a in range(-2, 3) for b in range(-2, 3) if max(abs(a), abs(b)) == 2]; [q.set(a, 1, b, "water") for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]
    [q.libre(a, 1, b, N_("banc_dos", f)) for a, b, f in ((5, -1, "west"), (5, 0, "west"), (0, 6, "north"), (1, 6, "north"))]; q.libre(-7, 1, 14, N_("lanterne_pierre")); q.libre(-7, 2, 14, N_("lanterne_pierre_haut"))
# ------------------------------------------------------------------ le quai de l'auberge
def ponton(p, a0, a1, L, larg=5):
    """Un ponton de bois sur pilotis : il avance de L dans l'eau (b negatif) puis tourne vers la droite."""
    def pieu(a, b, h=2): x, z = p.at(a, b); p.box(a, int(H[x-X0, z-Z0])+1-p.y, b, a, h, b, f"{POU}[axis=y]"); p.set(a, h, b, "dark_oak_planks"); p.set(a, h+1, b, LD)
    p.box(a0, 0, -L, a0+larg-1, 0, -1, "spruce_planks"); p.box(a0, 0, -L, a1, 0, -L+larg-1, "spruce_planks")
    for a in range(a0, a1+1):
        for b in (-L, -L+larg-1):
            if b != -L and a < a0+larg: continue
            pieu(a, b) if (a-a0) % 6 == 0 else p.set(a, 1, b, RAM)
    for b in range(-L+1, 0):
        for a in (a0, a0+larg-1):
            if a != a0 and b <= -L+larg-1: continue
            pieu(a, b) if (b+L) % 6 == 0 else p.set(a, 1, b, N_("rambarde", "east"))
QX = 648   # le bord du quai
def quai_auberge():
    s = (slice(QX+1-X0, 746-X0), slice(-92-Z0, 26-Z0)); e_ = np.minimum(np.minimum(Z[s]+92, 26-Z[s]), 746-X[s])+5*noise(X[s]/15, Z[s]/15, 6); prof = 58-(X[s]-QX)*.08+1.6*noise(X[s]/9, Z[s]/9, 5)+12*(1-smooth(e_/30)); H[s] = np.minimum(H[s], prof).astype(np.int16); q = H[s] < 62; V[s][q] = 0; WL[s][q] = 0; T[s][q] = pid("sand")
    plat(618, -62, QX, -2, 65, (PD, PD, "o:pave_clair", "o:pave_gris"), RG, 0)
    for z in range(-62, -1):
        for y in range(54, 66): V[QX-X0, z-Z0, y-Y0] = pid(PC if (z+62) % 9 == 0 or y == 65 else (RG, "o:falaise_claire", RG, RM)[int(R.integers(4))])
    p = E_(643, 65, -10); auberge(p); rail(p, -8, -5, 17, -5, 1, 6, True, 1); rail(p, 29, -5, 51, -5, 1, 6, True, 1); ponton(p.sub(0, 0, -5), 21, 40, 15)
    for a, b, e, f in ((-3, -3, "caisse_croix", "north"), (-3, -4, "tonneau_ferre", "north"), (-4, -3, "tonneau_ferre", "north"), (9, -4, "banc_dos", "south"), (10, -4, "banc_dos", "south"), (32, -1, "banc_dos", "north"), (33, -1, "banc_dos", "north"), (34, -1, "caisse_fleurie", "north"), (31, -1, "caisse_fleurie", "north"), (45, -3, "rouleau_corde", "north"), (46, -3, "caisse_croix", "north"), (47, -3, "caisse_croix", "north")): p.libre(a, 1, b, N_(e, f))
    x, z = p.at(12, -11); P(x, 63, z, 0).set(0, 0, 0, N_("barque_auvent"))
def batir_cite():
    quai_auberge(); place(); rue(); jardin_haut()
    terrasse(524, 40, 558, 102, 90, PAV, "e", 7, "e"); terrasse(552, -100, 582, -37, 86, PAV, "e", 7, "e") if 0 else plat(566, -100, 582, -37, 86, PAV, RG, 2)
    bains(E_(578, 86, -52)); bibliotheque(E_(554, 90, 98))
    # les volees : place -> rue -> bains ; rue -> jardin -> bibliotheque
    plat(580, 20, 588, 28, 74, PAV, RG, 2); volee(E_(597, 66, 27), 6, 11, 8); volee(P(566, 74, -22, 2, True), 6, 15, 12); volee(P(570, 74, 32, 0), 6, 14, 9); volee(E_(568, 83, 75), 8, 9, 7); plat(557, 66, 559, 77, 90, PAV, RG, 0)
    for x in range(565, 573):  # le petit pont du torrent, devant les bains
        for z in range(-56, -39): V[x-X0, z-Z0, 86-Y0] = pid(PC if x in (565, 572) else PD); V[x-X0, z-Z0, 87-Y0:92-Y0] = 0
    b = P(565, 86, -56); rail(b, 0, 0, 0, 16, 1, 8); rail(b, 7, 0, 7, 16, 1, 8)
    echoppe_longue(E_(562, 74, -3)); maison_tour(E_(561, 74, 24)); maison_haute(P(604, 66, 44, 0))
    chemin_([(622, -2), (621, 6), (619, 12)], 3.4, PAV, False); chemin_([(628, 30), (640, 34), (652, 36), (662, 40)], 2.4); chemin_([(630, -62), (632, -72), (640, -78)], 2.0); pont_ely(P(638, 64, -96), 19) if 0 else None
    # les sols du jeu deviennent les notres ; plus de demi-marches sous la cite
    for v, n in {"grass_block": "o:gazon_frais", "moss_block": "o:mousse_sol", "gravel": "o:gravier_ely", "sand": "o:sable_ely"}.items(): T[T == pid(v)] = pid(n)
    DEMI[USED] = False
    print("cite :", dict(INT.STATS), "passages", len(PASSAGES)); from moteur import PAL as L_; print("blocs inconnus", [n for n in L_ if n[:2] == "o:" and not os.path.exists(f"src/main/resources/assets/onepiecemod/blockstates/{n[2:].split('[')[0]}.json")])
