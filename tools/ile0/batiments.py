"""Les batiments des quatre villes. Partout : facade vers le nord du crayon (z=0), sol a y=0, on marche a y=1."""
import numpy as np
from moteur import *
R = np.random.default_rng(1108)
pick = lambda *a: a[int(R.integers(len(a)))]
SOL, POUTRE, ROND, CAL, LIS = "spruce_planks", "stripped_dark_oak_log[axis=y]", "dark_oak_log[axis=y]", "o:calcaire", "o:calcaire_lisse"
def poutre(a): return f"stripped_dark_oak_log[axis={a}]"
def rond(a): return f"dark_oak_log[axis={a}]"
def porte(p, a, b, y=1, m="spruce", f="south", double=False):
    for i in ((0, 1) if double else (0,)):
        for h in (0, 1): p.set(a+i, y+h, b, f"{m}_door[facing={f},half={'upper' if h else 'lower'},hinge={'right' if i else 'left'},open=false]")
def fenetre(p, a, y, b, f="north", h=2, volets=True, fleur=None):
    p.box(a, y, b, a, y+h-1, b, f"o:fenetre[facing={f}]"); dx, dz = D4[f]
    if volets:
        for s in (-1, 1):
            for q in range(h):
                if dz: p.libre(a+s, y+q, b+dz, f"o:volet[facing={f}]")
                else: p.libre(a+dx, y+q, b+s, f"o:volet[facing={f}]")
    if fleur: p.libre(a+dx, y-1, b+dz, f"o:jardiniere_{fleur}[facing={f}]")
def places(w): n = max(1, (w+1)//4); return sorted({int(round(v)) for v in np.linspace(1 if n > 1 else w//2, w-2 if n > 1 else w//2, n)})
def lierre(p, a0, a1, y0, y1, b, f="north", dens=.55, fleuri=.2):
    dx, dz = D4[f]
    for a in range(a0, a1+1):
        top = y1-int(R.integers(0, max(1, (y1-y0)//2+1)))
        for y in range(y0, top+1):
            if R.random() < dens+.3*(y1-y)/(y1-y0+1): p.libre(a if dz else b, y, b if dz else a, f"o:lierre{'_fleuri' if R.random() < fleuri else ''}[facing={f}]")
def cheminee(p, a, b, y0, y1, m="bricks", feu=False):
    p.box(a, y0, b, a, y1, b, m); p.set(a, y1+1, b, "campfire[lit=true,facing=north]" if feu else "brick_wall")
def maison(p, w, d, fl=2, mur="o:crepi_creme", toit="o:tuile_rouge", ax=None, bois=False, base="stone_bricks", balcon=False, fleur="rouge", cotes=False, feu=False, saillie=False):
    """Une maison de ville ou de campagne ; vide a l'interieur, avec ses planchers."""
    ax = ax or pick("x", "z"); H1 = 4*fl; p.sol(0, 0, w-1, d-1, SOL, base); p.box(0, 1, 0, w-1, H1+1, d-1, "air"); p.murs(0, 1, 0, w-1, H1, d-1, mur); p.murs(0, 1, 0, w-1, 1, d-1, base)
    for k in range(1, fl+1): p.box(1, 4*k, 1, w-2, 4*k, d-2, SOL)
    if bois:
        p.coins(0, 1, 0, w-1, H1, d-1, POUTRE)
        for k in range(1, fl+1): p.box(1, 4*k, 0, w-2, 4*k, 0, poutre("x")); p.box(1, 4*k, d-1, w-2, 4*k, d-1, poutre("x")); p.box(0, 4*k, 1, 0, 4*k, d-2, poutre("z")); p.box(w-1, 4*k, 1, w-1, 4*k, d-2, poutre("z"))
    else: p.coins(0, 1, 0, w-1, H1, d-1, pick(CAL, CAL, "stone_bricks") if mur[2:7] == "crepi" else mur)
    door = pick(w//2, 1, w-2) if w > 7 else w//2; ws = places(w)
    for k in range(fl):
        for a in ws:
            if k == 0 and abs(a-door) < 2: continue
            fenetre(p, a, 4*k+2, 0, fleur=fleur if R.random() < .6 else None); fenetre(p, a, 4*k+2, d-1, "south", volets=R.random() < .5)
        if cotes:
            for b in places(d): fenetre(p, 0, 4*k+2, b, "west", fleur=fleur if R.random() < .3 else None); fenetre(p, w-1, 4*k+2, b, "east")
    p.box(door, 1, 0, door, 3, 0, "air"); porte(p, door, 0); p.set(door, 3, 0, poutre("x")); p.set(door+(1 if door < w-2 else -1), 3, -1, "lantern[hanging=false]") if 0 else None
    p.libre(door, 4, -1, esc(toit, "south")); p.libre(door-1, 4, -1, esc(toit, "south")); p.libre(door+1, 4, -1, esc(toit, "south"))
    if balcon and fl > 1:
        a0, a1 = max(0, w//2-2), min(w-1, w//2+2); p.box(a0, 4, -2, a1, 4, -1, dal("spruce_planks", True)); p.box(a0, 5, -2, a1, 5, -2, "spruce_fence"); p.set(a0, 5, -1, "spruce_fence"); p.set(a1, 5, -1, "spruce_fence"); p.box(w//2, 5, 0, w//2, 6, 0, "air"); p.box(w//2-1, 5, -1, w//2+1, 7, -1, "air"); porte(p, w//2, 0, 5); p.set(a0, 3, -1, esc("spruce_planks", "south", True)); p.set(a1, 3, -1, esc("spruce_planks", "south", True))
    y = p.pignon(0, 0, w-1, d-1, H1, toit, ax, 1, mur if not bois else mur, 1)
    if ax == "z" and w >= 7: fenetre(p, w//2, H1+1, 0, h=1 if w < 9 else 2, volets=False)
    if R.random() < .7 or feu: a, b = (pick(1, w-2), d-3) if ax == "x" else (1 if R.random() < .5 else w-2, d//2+1); cheminee(p, a, b, H1+1, y+1 if feu else y, feu=feu)
    if R.random() < .3: lierre(p, 0, w-1, 1, H1-1, -1, dens=.25)
    return y
def chaumiere(p, w=9, d=8, feu=True):
    y = maison(p, w, d, 1, pick("o:crepi_blanc", "o:crepi_blanc", "o:crepi_creme"), "o:chaume", "x", True, "cobblestone", fleur=pick("rouge", "violette"), cotes=True, feu=feu)
    # un toit plus haut : une lucarne au milieu
    a = w//2; p.box(a-1, 5, 0, a+1, 6, 1, "o:crepi_blanc"); fenetre(p, a, 5, 0, h=2, volets=False, fleur="rouge"); p.set(a-1, 5, 0, POUTRE); p.set(a+1, 5, 0, POUTRE); p.set(a-1, 6, 0, POUTRE); p.set(a+1, 6, 0, POUTRE); p.pignon(a-1, 0, a+1, 2, 7, "o:chaume", "z", 1, "o:crepi_blanc", 0)
    # dedans : une piece et son grenier
    import interieurs as INT
    p.box(a, 5, 1, a, 6, 1, "air"); gren = set()
    for b in range(1, d-1):
        ht = 5+min(b, d-1-b); p.box(1, 5, b, w-2, ht-1, b, "air") if b > 1 else None
        if ht-5 >= 2: gren |= {(q, b) for q in range(1, w-1)}
    INT.meubler(p, {(q, b) for q in range(1, w-1) for b in range(1, d-1)}, [(4, gren)], INT.CAMP5, sol="stone_bricks")
def tour(p, c0, d0, c1, d1, h, m, toit=None, creneau=False, base=None):
    p.sol(c0, d0, c1, d1, "stone_bricks", base or m); p.box(c0, 1, d0, c1, h, d1, "air"); p.murs(c0, 1, d0, c1, h, d1, m); p.box(c0, 0, d0, c1, 0, d1, "stone_bricks")
    e = "south" # corniche
    p.box(c0-1, h, d0-1, c1+1, h, d0-1, esc(LIS, "south", True)); p.box(c0-1, h, d1+1, c1+1, h, d1+1, esc(LIS, "north", True)); p.box(c0-1, h, d0, c0-1, h, d1, esc(LIS, "east", True)); p.box(c1+1, h, d0, c1+1, h, d1, esc(LIS, "west", True)); p.box(c0, h, d0, c1, h, d1, LIS)
    if creneau: creneaux(p, c0-1, d0-1, c1+1, d1+1, h+1, m)
    if toit: p.pyramide(c0-1, d0-1, c1+1, d1+1, h+1, toit, 1)
def creneaux(p, a0, b0, a1, b1, y, m):
    p.murs(a0, y, b0, a1, y, b1, m)
    for a in range(a0, a1+1):
        for b in (b0, b1):
            if (a-a0) % 3 != 2 or a == a1: p.set(a, y+1, b, m)
    for b in range(b0, b1+1):
        for a in (a0, a1):
            if (b-b0) % 3 != 2 or b == b1: p.set(a, y+1, b, m)
def etendard(p, a, y1, b, n, f="north", c="rouge"): dx, dz = D4[f]; p.box(a+dx, y1-n+2, b+dz, a+dx, y1, b+dz, f"o:etendard_{c}[facing={f}]"); p.set(a+dx, y1-n+1, b+dz, f"o:etendard_{c}_bas[facing={f}]")
def etal(p, c="rouge", biens=("poisson", "pomme", "legume")):
    """Un etal de 5 x 4, l'auvent raye."""
    p.coins(0, 1, 0, 4, 3, 3, "spruce_fence")
    for a in range(-1, 6): t = "o:toile_"+(c if a % 2 else "blanche"); p.set(a, 3, -1, dal(t, True)); p.set(a, 4, 0, dal(t)); p.set(a, 4, 1, dal(t, True)); p.set(a, 4, 2, dal(t, True)); p.set(a, 4, 3, dal(t)); p.set(a, 3, 4, dal(t, True))
    for a in range(5): p.set(a, 1, 0, f"o:caisse_{biens[a % len(biens)]}" if a % 2 == 0 else "o:caisse_"+biens[(a//2) % len(biens)])
    p.set(0, 1, 2, "barrel[facing=up]"); p.set(4, 1, 2, "o:caisse"); p.set(4, 2, 2, "o:caisse_"+pick(*biens)); p.set(4, 1, 1, "o:caisse_"+biens[0]); p.set(2, 3, 1, "lantern[hanging=true]")
def bac(p, a, b, w=3, d=3, arbre=None):
    p.murs(a, 1, b, a+w-1, 1, b+d-1, dal("stone_bricks") if 0 else "stone_bricks"); p.box(a+1, 1, b+1, a+w-2, 1, b+d-2, "grass_block[snowy=false]"); 
    for i in range(1, w-1):
        for k in range(1, d-1): p.set(a+i, 2, b+k, pick("pink_tulip", "allium", "poppy", "oxeye_daisy", "azure_bluet"))
    if arbre: cypres(p, a+w//2, b+d//2, 2, arbre)
def cypres(p, a, b, y=1, h=9):
    p.box(a, y, b, a, y+h-3, b, "spruce_log[axis=y]"); L = "spruce_leaves[persistent=true,distance=7]"
    for i in range(2, h):
        r = 1 if i < h-2 else 0
        for i2 in range(-1, 2):
            for k in range(-1, 2):
                if abs(i2)+abs(k) <= r or (1 < i-1 < h//2 and R.random() < .6 and r): p.libre(a+i2, y+i-1, b+k, L)
    p.set(a, y+h-2, b, L); p.set(a, y+h-1, b, L)
def boule(p, a, y, b, r, L, h=None, trou=.12):
    n = int(np.ceil(r))
    for i in range(-n, n+1):
        for j in range(-n, n+1):
            for k in range(-n, n+1):
                q = (i*i+k*k)/r/r+j*j/((h or r)**2)
                if q < 1 and not (q > .7 and R.random() < trou*3): p.libre(a+i, y+j, b+k, L)
def arbre(p, a, b, y=1, kind="oak"):
    L = {"oak": "oak_leaves", "pomme": "o:feuilles_pommier", "birch": "birch_leaves", "azalee": "flowering_azalea_leaves"}[kind]+"[persistent=true,distance=7]"
    if kind in ("pomme", "azalee"): h = int(R.integers(2, 4)) if kind == "pomme" else 2; p.box(a, y, b, a, y+h, b, "oak_log[axis=y]"); boule(p, a, y+h+1, b, 2.5, L, 2.0); return
    h = int(R.integers(4, 7)); p.box(a, y, b, a, y+h, b, "oak_log[axis=y]"); boule(p, a, y+h+1, b, 3.0+R.random()*.8, L, 2.4); da, db = pick((2, 1), (-2, 1), (1, -2), (-1, -2)); boule(p, a+da, y+h-1, b+db, 2.2, L, 1.6)
def palmier(p, a, b, y=1):
    h = int(R.integers(6, 11)); dx, dz = pick((1, 0), (-1, 0), (0, 1), (0, -1)); x = z = 0.
    for i in range(h): p.set(a+int(x*dx), y+i, b+int(x*dz), "o:tronc_palmier[axis=y]"); x = (i/h)**2*2.6
    a += int(x*dx); b += int(x*dz); L = "o:feuilles_palmier[persistent=true,distance=1]"; y += h; p.set(a, y, b, L); p.libre(a+1, y-1, b, "o:tronc_palmier[axis=y]") if 0 else None
    for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)):
        n = 4 if i*k == 0 else 3
        for q in range(1, n+1): p.libre(a+i*q, y+(0 if q < 3 else -1 if q == 3 else -2), b+k*q, L)
        p.libre(a+i*2, y+1 if i*k == 0 else y, b+k*2, L) if 0 else None
def fontaine(p, r=5):
    p.box(-r, 0, -r, r, 0, r, "o:calcaire_lisse")
    for i in range(-r, r+1):
        for k in range(-r, r+1):
            q = np.hypot(i, k)
            if q <= r+.3: p.set(i, 1, k, CAL if q > r-.8 else "water[level=0]")
    p.box(0, 1, 0, 0, 4, 0, LIS); p.murs(-1, 3, -1, 1, 3, 1, esc(LIS, "north")); [p.set(i, 3, k, dal(LIS)) for i in (-1, 0, 1) for k in (-1, 0, 1) if i or k]; p.set(0, 4, 0, "o:calcaire_lisse"); p.set(0, 5, 0, "water[level=0]"); p.set(0, 5, 0, "sea_lantern"); p.set(0, 6, 0, dal(LIS))
def lustre(p, a, y, b, n=2):
    for i in range(n): p.set(a, y-i, b, "chain[axis=y]")
    y -= n; p.set(a, y, b, "dark_oak_fence"); [(p.set(a+i, y, b+k, "dark_oak_fence"), p.set(a+i, y+1, b+k, "lantern[hanging=false]")) for i, k in D4.values()]
def tapis(p, a0, b0, a1, b1, y=1, c="red"): p.box(a0, y, b0, a1, y, b1, c+"_carpet")
def lit(p, a, y, b, f="north", c="purple"): dx, dz = D4[f]; p.set(a, y, b, f"{c}_bed[facing={f},part=foot]"); p.set(a+dx, y, b+dz, f"{c}_bed[facing={f},part=head]")
def foyer(p, a, b, y=1, h=6, m="stone_bricks"):
    """Une cheminee ouverte vers le nord, 5 de large, 2 de fond."""
    p.box(a, y, b, a+4, y+3, b+1, m); p.box(a+1, y, b, a+3, y+1, b, "air"); p.box(a+1, y, b, a+3, y, b, "campfire[lit=true,facing=north]"); p.box(a, y+3, b-1, a+4, y+3, b-1, dal("spruce_planks", True)); p.box(a+1, y+4, b, a+3, y+h, b+1, m); p.set(a, y+4, b-1, "flower_pot"); p.set(a+4, y+4, b-1, "candle[candles=3,lit=true]")
def tablee(p, a, b, n=3):
    p.box(a, 1, b, a+n-1, 1, b, "o:table_bois"); p.set(a+n//2, 2, b, "candle[candles=2,lit=true]"); [p.set(a+i, 1, b+k, "o:tabouret") for i in range(n) for k in (-1, 1)]
# ------------------------------------------------------------------ ville commercante
def grande_porte(p):
    """Porte de la ville, 27 de large ; l'axe passe a a=0, l'exterieur au nord."""
    for s in (-1, 1):
        a0, a1 = (6, 14) if s > 0 else (-14, -6); tour(p, a0, -4, a1, 6, 24, CAL, None, True); p.box(a0-1, 1, -5, a1+1, 2, 7, "stone_bricks"); p.box(a0, 1, -4, a1, 2, 6, "stone_bricks"); p.box(a0+2, 25, -2, a1-2, 28, 4, CAL); p.pyramide(a0+1, -3, a1-1, 5, 29, "o:tuile_rouge", 1)
        for y in (8, 14, 20): p.box(a0, y, -4, a1, y, 6, LIS); [p.box(a, y+2, -4, a, y+3, -4, "iron_bars") for a in (a0+2, a1-2)] if y < 20 else None
        etendard(p, a0+4, 19, -4, 9); p.box(a0+4, 21, -6, a0+4, 21, -5, rond("z")); p.set(a0+4, 20, -6, "lantern[hanging=true]"); lierre(p, a0, a1, 3, 12, -5, dens=.2)
    p.sol(-5, -4, 5, 6, "o:pave_gris", "stone_bricks"); p.box(-5, 1, -1, 5, 18, 4, CAL); p.arche(-4, 4, 1, 11, -1, 4, CAL); p.box(-5, 13, -2, 5, 13, -2, rond("x")); p.box(-5, 16, -2, 5, 16, -2, rond("x")); [p.box(a, 13, -3, a, 13, 5, rond("z")) for a in (-3, 0, 3)]; p.box(-5, 18, -1, 5, 18, 4, LIS); creneaux(p, -5, -1, 5, 4, 19, CAL); [p.set(a, 12, -3, "lantern[hanging=true]") for a in (-3, 0, 3)]
    p.box(-4, 9, 1, 4, 10, 1, "iron_bars"); etendard(p, -2, 17, -1, 4); etendard(p, 2, 17, -1, 4)
def rempart(p, n, h=11, m=CAL):
    """Courtine le long de x, 5 d'epaisseur, creneaux au nord (dehors)."""
    p.sol(0, 0, n-1, 4, "stone_bricks", "stone_bricks"); p.box(0, 1, 0, n-1, h, 4, m); p.box(0, 1, 0, n-1, 2, 4, "stone_bricks"); p.box(0, h, 0, n-1, h, 4, LIS); p.box(0, h, -1, n-1, h, -1, esc(LIS, "south", True)); p.box(0, h+1, -1, n-1, h+1, -1, m); [p.set(a, h+2, -1, m) for a in range(n) if a % 3 != 2]; p.box(0, h+1, 4, n-1, h+1, 4, "spruce_fence")
    for a in range(4, n-4, 9): p.box(a, h-5, 0, a, h-4, 0, "iron_bars"); p.box(a, 1, -1, a+1, h-2, -1, "stone_bricks"); p.box(a, h-1, -1, a+1, h-1, -1, esc("stone_bricks", "south")); 
    lierre(p, 0, n-1, 2, h-2, -1, dens=.12)
def hotel(p):
    """Le grand batiment : nef a pignon, beffroi crenele a gauche, tour a toit rouge a droite. 56 x 44, l'axe a a=0."""
    p.sol(-30, -7, 30, 38, "o:pave_clair", "stone_bricks"); A = "o:crepi_rose"; T = "o:tuile_rouge"
    p.box(-30, 1, 0, 30, 3, 36, CAL)
    for i in range(3):  # les marches
        p.box(-14, 1, -6+2*i, 14, i, -6+2*i+1, LIS); p.box(-14, 1+i, -6+2*i, 14, 1+i, -6+2*i, esc(LIS, "south")); p.box(-14, 1+i, -5+2*i, 14, 1+i, -5+2*i, LIS)
    for a in (-15, -5, 5, 15): p.box(a, 1, -6, a, 4, -1, CAL); p.set(a, 5, -6, "spruce_fence"); p.set(a, 6, -6, "lantern[hanging=false]")
    q = p.sub(0, 3, 0); L = 34  # q : sol interieur a y=0
    # bas-cotes
    for s in (-1, 1): a0, a1 = (13, 20) if s > 0 else (-20, -13); q.box(a0, 1, 8, a1, 10, L, "air"); q.murs(a0, 1, 8, a1, 10, L, CAL); [q.box(a1 if s > 0 else a0, 3, b, a1 if s > 0 else a0, 7, b+1, "red_stained_glass_pane" if b % 2 else "yellow_stained_glass_pane") for b in range(12, L-2, 5)]; [q.box((a1+1) if s > 0 else a0-1, 1, b, (a1+1) if s > 0 else a0-1, 8, b, "stone_bricks") for b in range(10, L, 5)]; [q.box(a0-(0 if s > 0 else 1)+(i if s > 0 else 0), 11+(8-i if s > 0 else i)//2, 7, a0+(i if s > 0 else i-1), 11+(8-i if s > 0 else i)//2, L+1, dal(T, (8-i if s > 0 else i) % 2 == 1)) for i in range(0, 9)] if 0 else None; [q.box(a, 11+(k//2), 7, a, 11+(k//2), L+1, dal(T, k % 2 == 1)) for a, k in ((a, (21-a) if s > 0 else (a+21)) for a in range(a0 if s > 0 else a0-1, a1+2 if s > 0 else a1+1))]
    # nef
    q.box(-12, 1, 0, 12, 24, L, "air"); q.murs(-12, 1, 0, 12, 22, L, LIS); q.box(-12, 1, 0, 12, 22, 0, CAL)
    for a in (-12, -6, 6, 12): q.box(a, 1, -1, a, 21, -1, LIS); q.set(a, 22, -1, esc(LIS, "south"))
    for y in (10, 20): q.box(-12, y, -1, 12, y, -1, dal(LIS, True)); q.box(-12, y, 0, 12, y, 0, A)
    q.arche(-3, 3, 1, 8, -1, 0, LIS); q.arche(-10, -8, 1, 6, 0, 0, LIS); q.arche(8, 10, 1, 6, 0, 0, LIS)
    for a in (-10, -8, 8, 10, -9, 9): pass
    for i in range(-3, 4): q.box(i, 12, 0, i, 18-abs(i)//2, 0, pick("red_stained_glass", "yellow_stained_glass", "orange_stained_glass", "light_blue_stained_glass"))
    for a in (-9, 9): q.box(a-1, 12, 0, a+1, 16, 0, "o:fenetre[facing=north]")
    q.pignon(-12, 0, 12, L, 23, T, "z", 1, CAL, 0)
    for i in range(14): # pignon en gradins, plus haut que le toit
        y = 23+i; a = 13-i
        if i % 2 == 0: q.box(-a, y, -1, -a+1, y+2, 0, CAL); q.box(a-1, y, -1, a, y+2, 0, CAL); q.box(-a, y+3, -1, -a+1, y+3, 0, dal(A[:0]+T)); q.box(a-1, y+3, -1, a, y+3, 0, dal(T)); q.box(-a+1, y, 0, a-1, y+1, 0, CAL)
    q.box(-1, 36, -1, 1, 40, 0, CAL); q.set(0, 38, -1, "sea_lantern"); q.box(-2, 27, 0, 2, 31, 0, "yellow_stained_glass"); q.box(-2, 27, 0, -2, 31, 0, A); q.box(2, 27, 0, 2, 31, 0, A); q.box(-2, 31, 0, 2, 31, 0, A)
    etendard(q, -6, 19, -1, 9); etendard(q, 6, 19, -1, 9)
    # beffroi
    tour(q, -26, -2, -14, 10, 44, CAL, None, True); [q.box(-26, y, -2, -14, y, 10, A) for y in (10, 22, 34)]; q.box(-25, 1, -1, -15, 43, 9, "air"); q.box(-24, 45, 0, -16, 45, 8, LIS); q.box(-23, 46, 1, -17, 50, 7, "air"); q.coins(-23, 46, 1, -17, 50, 7, CAL); q.pyramide(-24, 0, -16, 8, 51, T, 1)
    for a, b, f in ((-20, -2, 0), (-20, 10, 0), (-26, 4, 1), (-14, 4, 1)):
        q.box(a-(0 if f else 2), 36, b-(2 if f else 0), a+(0 if f else 2), 41, b+(2 if f else 0), "air")
        for y in (4, 13, 17, 25, 29): q.box(a-(0 if f else 1), y, b-(1 if f else 0), a+(0 if f else 1), y+2, b+(1 if f else 0), "glass_pane")
    q.box(-20, 41, 2, -20, 41, 6, rond("z")); q.set(-20, 40, 4, "bell[attachment=ceiling,facing=north]"); q.box(-25, 35, -1, -15, 35, 9, SOL); q.box(-25, 1, 9, -25, 44, 9, "ladder[facing=north]"); q.box(-24, 45, 8, -24, 45, 8, "air") if 0 else None; q.set(-25, 35, 9, "ladder[facing=north]"); etendard(q, -20, 21, -2, 7)
    # tour de droite
    tour(q, 14, -2, 24, 8, 30, CAL, T); [q.box(14, y, -2, 24, y, 8, A) for y in (10, 20)]; q.box(15, 1, -1, 23, 29, 7, "air"); etendard(q, 19, 19, -2, 7)
    for y in (4, 13, 24): q.box(18, y, -2, 20, y+3, -2, "glass_pane"); q.box(24, y, 2, 24, y+3, 4, "glass_pane")
    q.box(-14, 1, 3, -12, 4, 5, "air"); q.box(12, 1, 3, 14, 4, 5, "air"); q.box(-13, 0, 3, -13, 0, 5, CAL); q.box(13, 0, 3, 13, 0, 5, CAL); q.box(-13, 1, 2, -13, 4, 2, CAL); q.box(-13, 1, 6, -13, 4, 6, CAL); q.box(-13, 5, 2, -13, 5, 6, CAL); q.box(13, 1, 2, 13, 4, 2, CAL); q.box(13, 1, 6, 13, 4, 6, CAL); q.box(13, 5, 2, 13, 5, 6, CAL)
    # interieur : piliers, tapis, bancs, estrade
    q.box(-12, 0, 0, 12, 0, L, "polished_andesite"); [q.box(a, 0, b, a, 0, b, LIS) for a in range(-11, 12) for b in range(1, L) if (a+b) % 2]
    for s in (-1, 1):
        q.box(12*s, 1, 9, 12*s, 6, L-2, "air"); [(q.box(12*s, 1, b, 12*s, 6, b, LIS), q.set(12*s, 6, b+1, esc(LIS, "north", True)), q.set(12*s, 6, b-1, esc(LIS, "south", True))) for b in range(9, L, 5)]
        [etendard(q, 12*s, 16, b, 6, "west" if s > 0 else "east") for b in range(6, L-2, 7)]
        for b in range(8, 24, 3): q.box(3*s, 1, b, 9*s, 1, b, esc("dark_oak_planks", "north" if 0 else "north")) if s > 0 else q.box(-9, 1, b, -3, 1, b, esc("dark_oak_planks", "north"))
        for b in range(12, L-3, 5): a = 19*s; q.box(a, 1, b, a, 3, b+1, "bookshelf"); q.set(16*s, 1, b, "o:table_bois"); q.set(16*s, 2, b, "lantern[hanging=false]"); q.set(16*s, 1, b+1, "o:tabouret")
    tapis(q, -1, 1, 1, 27); q.box(-8, 1, 28, 8, 1, L-1, LIS); q.box(-1, 1, 27, 1, 1, 27, esc(LIS, "south")); q.box(-8, 1, 27, -2, 1, 27, esc(LIS, "south")); q.box(2, 1, 27, 8, 1, 27, esc(LIS, "south")); tapis(q, -1, 28, 1, L-1, 2); q.set(0, 2, 29, "lectern[facing=north]"); q.set(0, 2, 32, esc("quartz_block", "south")); [q.box(a, 2, 32, a, 5, 32, "o:calcaire") for a in (-1, 1)]; q.set(0, 5, 32, "gold_block"); [etendard(q, a, 17, L, 10) for a in (-7, -3, 3, 7)]; [lustre(q, 0, 22, b, 9) for b in (7, 15, 23)]; [q.box(a, 23, 1, a, 23, L-1, rond("z")) for a in (-8, 8)]
    for b in range(3, L, 6): q.box(-11, 23, b, 11, 23, b, rond("x"))
def galerie(p, n, etages=2):
    """Arcades sur deux niveaux, n travees de 5, une rangee de boutiques fermees derriere. Profondeur 13."""
    w = 5*n; h = 6; p.sol(0, 0, w, 12, "o:pave_clair", "stone_bricks"); p.box(0, 1, 0, w, 12, 12, "air")
    for k in range(etages):
        y = k*h; p.box(0, y+h, 0, w, y+h, 12, LIS); p.murs(0, y+1, 5, w, y+h-1, 12, pick("o:crepi_creme", "o:crepi_jaune", "o:crepi_rose") if k else CAL)
        for i in range(n+1): a = 5*i; p.box(a, y+1, 0, a, y+h, 0, CAL); p.box(a, y+h, 0, a, y+h, 4, CAL)
        for i in range(n):
            a = 5*i; p.set(a+1, y+h-1, 0, esc(CAL, "west", True)); p.set(a+4, y+h-1, 0, esc(CAL, "east", True))
            if k: p.box(a+1, y+1, 0, a+4, y+1, 0, "spruce_fence"); fenetre(p, a+2, y+2, 5, fleur=None); fenetre(p, a+2, y+2, 12, "south")
            elif i % 2 == 0: p.box(a+2, 1, 5, a+3, 2, 5, "air"); porte(p, a+2, 5, double=True); p.box(a+1, 3, 5, a+4, 3, 5, "o:fenetre[facing=north]")
            else: p.box(a+1, 2, 5, a+4, 3, 5, "o:fenetre[facing=north]"); p.box(a+1, 1, 4, a+4, 1, 4, "o:caisse_"+pick("pomme", "pain", "legume", "fromage"))
            p.set(a+2, y+h-1, 2, "lantern[hanging=true]")
    y = etages*h; p.box(0, y, -1, w, y, -1, esc(LIS, "south", True)); p.pignon(0, 0, w, 12, y+1, "o:tuile_rouge", "x", 1, CAL, 0)
def pont_ruelle(p, n, y=6):
    """Une arche de pierre entre deux maisons, au-dessus d'une ruelle de n blocs."""
    p.box(0, y, 0, n-1, y+3, 2, "o:crepi_creme"); p.box(0, y, 0, n-1, y, 2, CAL); p.box(0, y-1, 0, 0, y-1, 2, esc(CAL, "west", True)); p.box(n-1, y-1, 0, n-1, y-1, 2, esc(CAL, "east", True)); p.box(n//2, y+1, 0, n//2, y+2, 0, "o:fenetre[facing=north]"); p.box(n//2, y+1, 2, n//2, y+2, 2, "o:fenetre[facing=south]"); p.pignon(0, 0, n-1, 2, y+4, "o:tuile_rouge", "x", 1, None, 0); lierre(p, 0, n-1, y, y+3, -1, dens=.5, fleuri=.5)
# ------------------------------------------------------------------ village portuaire
def phare(p, h=34, petit=False):
    r = 3 if petit else 5; m = "o:crepi_blanc" if not petit else "cobblestone"; p.sol(-r-1, -r-1, r+1, r+1, "stone_bricks", "stone_bricks")
    def rond_(q, y0, y1, st, plein=False):
        for i in range(-r-3, r+4):
            for k in range(-r-3, r+4):
                e = np.hypot(i, k)
                if e < q+.4 and (plein or e >= q-.62): p.box(i, y0, k, i, y1, k, st)
    rond_(r+1, 1, 2, "stone_bricks", True); 
    for y in range(1, h+1): q = r-(y > h*.45)*1; rond_(q-1, y, y, "air", True) if y > 0 else None; rond_(q, y, y, ("red_concrete" if not petit else "stone_bricks") if h*.42 < y < h*.62 else m)
    for y in range(6, h, 6): rond_(r-1-(y > h*.45), y, y, SOL, True)
    q = r-1; p.box(0, 1, q-1 if 0 else q-0, 0, h+1, q, "stone_bricks") if 0 else None; k = r-2-(1 if r > 3 else 0); p.box(0, 1, k+1, 0, h+1, k+1, m); p.box(0, 1, k, 0, h+1, k, "ladder[facing=north]")
    for y in range(8, h-3, 7):
        q = r-(y > h*.45); p.box(q, y, 0, q, y+1, 0, "glass_pane"); p.box(0, y, -q, 0, y+1, -q, "glass_pane"); p.box(-q, y, 0, -q, y+1, 0, "glass_pane")
    # galerie et lanterne
    q = r+2 if not petit else r+1; rond_(q, h+1, h+1, "spruce_planks", True); p.set(0, h+1, k, "ladder[facing=north]"); rond_(q, h+2, h+2, "spruce_fence"); rond_(q-1, h, h, dal("spruce_planks", True)); rond_(r-2, h+2, h+5, "glass"); [p.box(i*(r-2), h+2, j*(r-2), i*(r-2), h+5, j*(r-2), "spruce_fence") for i, j in D4.values()]; p.box(0, h+2, -(r-2), 0, h+3, -(r-2), "air"); p.box(0, h+3, 0, 0, h+4, 0, "sea_lantern"); p.set(0, h+2, 0, "gold_block"); p.set(0, h+5, 0, "glowstone")
    if not petit: p.box(-1, h+3, 1, 1, h+4, 1, "sea_lantern") if 0 else None
    p.box(-(r-1), h+6, -(r-1), r-1, h+6, r-1, "o:tuile_rouge"); p.pyramide(-r+1, -r+1, r-1, r-1, h+7, "o:tuile_rouge", 1); p.box(0, 1, -r-1, 0, 3, -r+1, "air"); porte(p, 0, -r+(0 if petit else 0)); p.box(0, 1, -r-1, 0, 2, -r-1, "air"); p.set(0, 1, -r-1, esc("stone_bricks", "south")) if 0 else None
    if not petit: p.set(-2, 1, 2, "o:table_bois"); p.set(-2, 2, 2, "candle[candles=2,lit=true]"); p.set(-3, 1, 1, "o:tabouret"); p.set(2, 1, 2, "barrel[facing=up]"); lit(p, 3, 1, 1, "south", "red") if 0 else None; p.set(3, 1, 0, "@barrel")
def entrepot(p, w=17, d=24):
    """Grand entrepot de pierre a pignon sur le quai, meuble de caisses."""
    M = "stone_bricks"; h = 9; p.sol(0, 0, w-1, d-1, "smooth_stone", M); p.box(0, 1, 0, w-1, h+9, d-1, "air"); p.murs(0, 1, 0, w-1, h, d-1, M); c = w//2; p.box(0, 0, 0, w-1, 0, d-1, "smooth_stone")
    for b in range(0, d, 6): [(p.box(a, 1, b, a, h, b, "polished_andesite"), p.box(a+(-1 if a == 0 else 1), 1, b, a+(-1 if a == 0 else 1), h-2, b, M), p.set(a+(-1 if a == 0 else 1), h-1, b, esc(M, "east" if a == 0 else "west"))) for a in (0, w-1)]
    for b in range(3, d-1, 6): [p.box(a, 5, b, a, 7, b, "glass_pane") for a in (0, w-1)]
    p.pignon(0, 0, w-1, d-1, h, "o:tuile_rouge", "z", 1, M, 1); p.arche(c-3, c+3, 1, 7, 0, 0, M)
    for s in (-1, 1):  # les vantaux ouverts
        for i in range(3): p.box(c+s*(4+i), 1, -1, c+s*(4+i), 6-(i == 2), -1, "spruce_trapdoor[facing=north,half=bottom,open=true]")
    p.box(c-1, h+2, 0, c+1, h+4, 0, "o:fenetre[facing=north]"); p.box(c, h+5, -3, c, h+5, 0, rond("z")); p.box(c, h+1, -3, c, h+4, -3, "chain[axis=y]"); p.set(c, h, -3, "o:caisse"); [p.set(c+s*5, 6 if 0 else 8, -1, "lantern[hanging=false]") for s in ()]
    for b in range(5, d-2, 6): p.box(1, h, b, w-2, h, b, rond("x")); p.pend(c, h-1, b, 2)
    for b in range(2, d-2):
        for a in (1, 2, w-3, w-2):
            t = int(R.integers(0, 4)) if b % 6 < 4 else 0
            for y in range(1, t+1): p.set(a, y, b, "@barrel" if y == 1 and R.random() < .04 else pick("o:caisse", "o:caisse", "barrel[facing=up]", "o:caisse_poisson", "o:caisse_pomme", "hay_block[axis=y]", "barrel[facing=up]"))
    p.set(c, 1, d-3, "@chest")
def etal_poisson(p, c="bleue"): etal(p, c, ("poisson", "poisson")); p.set(1, 1, 0, "packed_ice"); p.set(3, 1, 0, "packed_ice"); p.set(5, 1, 1, "barrel[facing=up]")
def grue(p):
    p.box(-2, 1, -2, 2, 1, 2, "stone_bricks"); p.coins(-1, 2, -1, 1, 8, 1, "spruce_log[axis=y]"); p.box(-2, 9, -2, 2, 9, 2, SOL); p.murs(-2, 10, -2, 2, 10, 2, "spruce_fence"); p.box(0, 2, 0, 0, 15, 0, "spruce_log[axis=y]")
    for i in range(12): p.set(0, 10+i*7//11, -i, "spruce_log[axis=z]"); p.set(0, 11+i*7//11, -i, "spruce_log[axis=z]") if i < 11 and (i+1)*7//11 > i*7//11 else None
    p.box(0, 8, -11, 0, 16, -11, "chain[axis=y]"); p.box(-1, 6, -12, 1, 7, -10, "o:caisse"); p.box(0, 11, 1, 0, 13, 4, "cobblestone") if 0 else p.box(-1, 10, 2, 1, 12, 4, "cobblestone")
def ponton(p, n, w=5, y=1, lanternes=True):
    """Un ponton qui part vers le nord (z negatifs) sur n blocs."""
    for b in range(0, n, 5):
        for a in (0, w-1):
            for q in range(y-1, y-26, -1):
                if q+p.y <= p.h(a, -b)+p.y: break
                p.set(a, q, -b, "spruce_log[axis=y]")
            p.set(a, y+1, -b, "spruce_log[axis=y]")
            if lanternes and b % 10 == 0: p.set(a, y+2, -b, "lantern[hanging=false]")
    p.box(0, y, -n+1, w-1, y, 0, "spruce_planks")
    for a in (0, w-1): p.box(a, y, -n+1, a, y, 0, "stripped_spruce_log[axis=z]")
    # l'acces : des marches de bois jusqu'au sol, aussi large que le ponton
    from verif import PONTONS
    p.box(1, y+1, -n+1, w-2, y+3, 0, "air"); fin = 1
    for j in range(1, 16):
        g = max(p.h(a, j) for a in range(1, w-1)); q = y-j+1; fin = j
        if q <= g: break
        for a in range(w):
            for h in range(p.h(a, j)+1, q): p.set(a, h, j, "spruce_planks")
            p.set(a, q, j, esc("spruce_planks", "north")); p.box(a, q+1, j, a, q+3, j, "air")
        i, k = p.rect(0, j, w-1, j); USED[i, k] = True
    d, e = p.at(w//2, fin+1), p.at(w//2, -n+3); PONTONS.append(("ponton", (d[0], int(H[d[0]-X0, d[1]-Z0]), d[1]), (e[0], p.y+y, e[1])))
def voilier(p, L=30, mats=2, voile="white_wool", bande=None):
    """Un voilier de bois sombre a quai ; proue au nord, flottaison y=0."""
    B = max(3, L//7); p2 = {}; Dk = 3
    def demi(t): return B*min(1, (1-abs(max(0, t-.45)/.55)**2.2))*(1 if t > .1 else .8+2*t)
    for i in range(L):
        t = i/(L-1); b = -i+L//2; w = max(0, demi(t)); rise = int(max(0, t-.7)*8)+(2 if t < .22 else 0)
        for y in range(-3, Dk+1+rise+1):
            q = w*min(1, .45+.55*(y+3)/4); n = int(round(q))
            if y <= Dk-1 and y > -3: p.box(-n, y, b, n, y, b, "air")
            if y == -3: p.box(-n, y, b, n, y, b, "dark_oak_planks"); continue
            m = "dark_oak_planks" if y != Dk else "stripped_spruce_log[axis=z]"
            if y > Dk+rise: 
                [p.set(s*n, y, b, "dark_oak_fence") for s in (-1, 1)]; continue
            [p.set(s*n, y, b, m) for s in (-1, 1)]
            if i in (0, L-1) or n == 0: p.box(-n, y, b, n, y, b, m)
        n = int(round(w)); d = Dk-1+(2 if t < .22 else 0); p.box(-max(0, n-1), d, b, max(0, n-1), d, b, "spruce_planks")
        if t < .22 and i == int(L*.22): p.box(-n+1, Dk-1, b, n-1, d, b, "dark_oak_planks")
    zf = L//2-L+1
    for q in range(8): p.set(0, Dk+3+q//2, zf-q, "stripped_spruce_log[axis=z]")
    ms = [(.36, L*3//4+2), (.68, L*3//4-2)][:mats] if mats > 1 else [(.5, L*3//4)]
    for t, hm in ms:
        b = -int(t*L)+L//2; p.box(0, Dk, b, 0, Dk+hm, b, "stripped_dark_oak_log[axis=y]"); y = Dk+4
        for k, (hv, wv) in enumerate(((hm*.4, B+3), (hm*.3, B+1), (hm*.16, B-1))):
            hv = int(hv); 
            if hv < 2: continue
            p.box(-wv-1, y+hv+1, b-1, wv+1, y+hv+1, b-1, "spruce_log[axis=x]")
            for j in range(hv+1): bul = 1+int(round(1.4*np.sin(np.pi*(j+.5)/(hv+1)))); p.box(-wv, y+j, b-bul, wv, y+j, b-bul, bande if bande and j % 4 == 1 else voile)
            y += hv+2
        p.set(0, Dk+hm+1, b, "spruce_fence"); p.box(0, Dk+hm+1, b+1, 0, Dk+hm+1, b+3, "red_wool")
        [p.box(s*B, Dk+1, b+1, s*B, Dk+1, b+1, "chain[axis=y]") for s in (-1, 1)]
    p.set(0, Dk+3, L//2, "lantern[hanging=false]"); p.set(-2 if B > 3 else -1, Dk, 2, "barrel[facing=up]"); p.set(1, Dk, 3, "o:caisse")
def barque(p):
    for b in range(-3, 4): w = 1 if abs(b) < 3 else 0; [p.set(s*(w+1) if w else 0, 0, b, dal("spruce_planks", True) if 0 else esc("spruce_planks", "west" if s > 0 else "east") if w else "spruce_planks") for s in (-1, 1)]; p.box(-w, 0, b, w, 0, b, dal("spruce_planks")) if w else None
def chantier(p):
    """Hangar ouvert, une coque en construction dessous. 21 x 34."""
    p.sol(0, 0, 20, 33, "gravel", "stone_bricks")
    for b in range(0, 34, 8): [(p.box(a, 1, b, a, 11, b, "spruce_log[axis=y]"), p.set(a+(1 if a == 0 else -1), 10, b, esc("spruce_planks", "west" if a == 0 else "east", True))) for a in (0, 20)]; p.box(0, 11, b, 20, 11, b, "spruce_log[axis=x]"); p.pend(10, 10, b, 1)
    p.box(0, 11, 0, 0, 11, 33, "spruce_log[axis=z]"); p.box(20, 11, 0, 20, 11, 33, "spruce_log[axis=z]"); p.pignon(0, 0, 20, 33, 12, "o:tuile_rouge", "z", 1, None, 1)
    p.box(10, 2, 4, 10, 2, 28, "stripped_dark_oak_log[axis=z]"); [p.box(10, 1, b, 10, 1, b, "spruce_log[axis=x]") for b in range(5, 29, 4)]
    for b in range(4, 29, 2):
        t = (b-4)/24; w = 5*min(1, 2.4*t+.25)*(1 if t < .7 else 1-(t-.7)*1.2)
        for j in range(7): q = int(round(w*min(1, .3+.75*np.sqrt(j/6)))); [p.set(10+s*q, 2+j, b, "stripped_oak_log[axis=y]") for s in (-1, 1)]
        if b > 12: [p.box(10+s*int(round(w*min(1, .3+.75*np.sqrt(j/6)))), 2+j, b, 10+s*int(round(w*min(1, .3+.75*np.sqrt(j/6)))), 2+j, b+1, "oak_planks") for s in (-1, 1) for j in range(4)]
    p.box(1, 1, 3, 2, 3, 8, "oak_planks"); p.box(18, 1, 12, 19, 2, 18, "spruce_log[axis=z]"); p.set(18, 1, 5, "o:table_bois"); p.set(18, 1, 6, "crafting_table"); p.set(18, 1, 7, "stonecutter[facing=west]"); p.set(18, 1, 8, "anvil[facing=north]")
def cabane(p):
    p.sol(0, 0, 8, 6, SOL, "stone_bricks"); p.box(0, 1, 0, 8, 5, 6, "air"); p.murs(0, 1, 0, 8, 4, 6, "spruce_planks"); p.coins(0, 1, 0, 8, 4, 6, "spruce_log[axis=y]"); porte(p, 2, 0); fenetre(p, 5, 2, 0, volets=False); p.pignon(0, 0, 8, 6, 4, "o:chaume", "x", 1, "spruce_planks"); p.box(1, 1, -1, 1, 3, -1, "air"); p.box(-1, 1, 1, -1, 3, 5, "o:filet[facing=west]"); p.set(6, 1, -1, "o:caisse_poisson"); p.set(7, 1, -1, "barrel[facing=up]"); p.set(8, 1, -1, "o:caisse_poisson")
def vigie(p):
    p.box(-3, 1, -3, 3, 3, 3, "stone_bricks"); p.coins(-3, 4, -3, 3, 16, 3, "spruce_log[axis=y]"); [p.murs(-3, y, -3, 3, y, 3, "spruce_log[axis=x]") for y in (9, 16)]; p.box(-4, 17, -4, 4, 17, 4, SOL); p.murs(-4, 18, -4, 4, 18, 4, "spruce_fence"); p.coins(-3, 18, -3, 3, 21, 3, "spruce_log[axis=y]"); p.pyramide(-5, -5, 5, 5, 22, "o:tuile_rouge"); p.box(2, 1, 0, 2, 17, 0, "ladder[facing=west]"); p.box(3, 1, 0, 3, 17, 0, "spruce_planks"); p.set(0, 21, 0, "lantern[hanging=true]"); p.set(0, 22, 0, SOL); p.box(2, 1, 0, 2, 3, 0, "ladder[facing=west]"); p.box(1, 1, 0, 1, 2, 0, "air"); p.box(0, 1, -3, 1, 2, 0, "air")
# ------------------------------------------------------------------ village des moulins
def moulin(p, h=20):
    """Tour de moulin a pans, qui se resserre ; les ailes sont animees par le bloc moyeu."""
    # la terrasse de pierre, son escalier, ses massifs
    p.sol(-9, -9, 9, 9, "stone_bricks", "stone_bricks"); p.box(-9, 1, -9, 9, 3, 9, "stone_bricks"); [p.box(a, 1, b, a, int(R.integers(1, 4)), b, pick("cobblestone", "mossy_stone_bricks", "andesite")) for a in range(-9, 10) for b in (-9, 9) if R.random() < .35]; p.murs(-9, 4, -9, 9, 4, 9, "spruce_fence"); p.coins(-9, 4, -9, 9, 4, 9, "stone_bricks"); p.coins(-9, 5, -9, 9, 5, 9, "lantern[hanging=false]"); p.sol(-4, -13, 4, -10, "dirt_path", "dirt")
    for i in range(3): p.box(-2, 1, -12+i, 2, i, -12+i, "stone_bricks"); p.box(-2, 1+i, -12+i, 2, 1+i, -12+i, esc("stone_bricks", "south")); [p.box(a, 1, -12+i, a, 1+i, -12+i, "stone_bricks") for a in (-3, 3)]
    p.box(-2, 4, -9, 2, 4, -9, "air"); [p.set(a, 2, -12, "lantern[hanging=false]") for a in (-3, 3)]
    for f, dens in (("north", .5), ("south", .5), ("east", .4), ("west", .4)): [p.libre(*((a, y, -10) if f == "north" else (a, y, 10) if f == "south" else (10, y, a) if f == "east" else (-10, y, a)), f"o:lierre{'_fleuri' if R.random() < .4 else ''}[facing={f}]") for a in range(-9, 10) for y in (1, 2, 3) if R.random() < dens and not (f == "north" and abs(a) < 4)]
    for a, b in ((-7, -12), (-6, -12), (6, -12), (7, -12), (8, -13), (-8, -12)): p.libre(a, 1, b, pick("allium", "poppy", "pink_tulip", "oxeye_daisy"))
    for a, b, n in ((5, -11, 2), (6, -11, 1), (-5, -11, 1), (-6, -11, 1)): p.box(a, 1, b, a, n, b, "hay_block[axis=x]" if a > 0 else "barrel[facing=up]")
    p = p.sub(0, 3, 0)
    for y in range(1, h+1):
        r = 5-(y > 7)-(y > 14); m = "stone_bricks" if y < 3 else CAL; p.box(-r, y, -r, r, y, r, "air"); p.murs(-r, y, -r, r, y, r, m)
        if y in (3, 7, 8, 14, 15, h): p.box(-r, y, -r, r, y, -r, poutre("x")); p.box(-r, y, r, r, y, r, poutre("x")); p.box(-r, y, -r, -r, y, r, poutre("z")); p.box(r, y, -r, r, y, r, poutre("z"))
        p.coins(-r, y, -r, r, y, r, POUTRE)
        if y in (7, 14): p.box(-r+1, y, -r+1, r-1, y, r-1, SOL)
    for y, r in ((4, 5), (10, 4), (17, 3)):
        for f, (dx, dz) in D4.items():
            if not (y == 17 and f == "north"): p.box(dx*r, y, dz*r, dx*r, y+1, dz*r, f"o:fenetre[facing={f}]")
    p.box(-1, 1, -5, 1, 4, -5, "stone_bricks"); porte(p, 0, -5); [p.set(a, 4, -6, esc("stone_bricks", "south")) for a in (-1, 0, 1)]; [p.set(a, 3, -6, "lantern[hanging=true]") for a in (-1, 1)]
    for f, (dx, dz) in D4.items():  # des contreforts de bois en bas
        for s in (-2, 2):
            if f != "north": p.box(dx*6+(s if dz else 0), 1, dz*6+(s if dx else 0), dx*6+(s if dz else 0), 6, dz*6+(s if dx else 0), POUTRE); p.set(dx*6+(s if dz else 0), 7, dz*6+(s if dx else 0), esc("spruce_planks", {"south": "north", "east": "west", "west": "east"}[f]))
    [p.box(a, 1, b, a, 3, b, "spruce_log[axis=y]") for a in (-8,) for b in (-3, 2)]; [p.box(a, 4+(a+9)//2, -4, a, 4+(a+9)//2, 3, dal("o:tuile_verte", (a+9) % 2 == 1)) for a in range(-9, -5)]; p.box(-7, 1, 0, -7, 2, 1, "hay_block[axis=x]"); p.set(-7, 1, -2, "o:sac"); p.set(-6, 1, -2, "o:sac"); p.set(-1, 3, -6, "lantern[hanging=true]") if 0 else None
    p.pyramide(-4, -4, 4, 4, h+1, "o:tuile_verte", 1); p.box(0, h-1, -5, 0, h-1, -3, rond("z")); p.set(0, h-1, -6, "o:moyeu_moulin[facing=north]"); x, z = p.at(0, -6); SAILS.append([x, p.y+h-1, z])
    p.box(3, 1, 0, 3, h-1, 0, "ladder[facing=west]") if 0 else p.box(0, 1, 2, 0, 14, 2, "ladder[facing=north]"); p.box(0, 1, 3, 0, 14, 3, "spruce_log[axis=y]")
    # dedans : les meules, les sacs, l'arbre qui descend
    p.box(-2, 1, -1, -1, 1, 0, "smooth_stone"); p.box(-2, 2, -1, -1, 2, 0, "smooth_stone_slab[type=bottom]"); p.box(-2, 8, -2, -2, h-1, -2, "stripped_spruce_log[axis=y]"); p.set(3, 1, 3, "hay_block[axis=y]"); p.set(3, 2, 3, "hay_block[axis=y]"); p.set(3, 1, 2, "@barrel"); p.set(2, 1, 3, "barrel[facing=up]"); p.box(2, 1, -3, 3, 1, -3, "o:sac"); p.set(3, 1, -2, "o:sac"); p.set(-3, 1, 3, "composter"); p.set(-2, 8, 2, "hay_block[axis=x]"); p.set(2, 8, -2, "o:caisse_pain"); p.pend(1, 6, 1, 1); p.pend(1, 13, 1, 1)
    p.set(7, 1, -4, "o:sac"); p.set(6, 1, -4, "hay_block[axis=x]"); p.set(6, 1, -3, "hay_block[axis=x]"); p.set(6, 2, -4, "hay_block[axis=x]"); p.set(-6, 1, 3, "barrel[facing=up]"); p.set(-6, 1, 4, "o:caisse_legume")
def ferme(p, w=13, d=9):
    t = pick("o:tuile_rouge", "o:chaume", "o:chaume"); y = maison(p, w, d, pick(1, 2, 2), pick("o:crepi_blanc", "o:crepi_creme", "o:crepi_jaune"), t, "x", True, "cobblestone", cotes=True, feu=True); p.box(-6, 1, 1, -1, 4, d-2, "air"); p.sol(-6, 1, -1, d-2, "coarse_dirt", "cobblestone"); [p.box(a, 1, b, a, 3, b, "spruce_log[axis=y]") for a in (-6,) for b in (1, d-2)]; [p.box(a, 4+(a+6)//3, 0, a, 4+(a+6)//3, d-1, dal(t, (a+6) % 3 == 2)) for a in range(-7, 0)]
    for _ in range(6): a, b = int(R.integers(-5, -1)), int(R.integers(2, d-2)); p.box(a, 1, b, a, 1+int(R.integers(0, 2)), b, pick("hay_block[axis=y]", "hay_block[axis=x]", "barrel[facing=up]", "o:caisse_legume"))
def champ(p, w, d, crop):
    """Un champ clos : terre labouree, rigole d'eau, cloture et lanternes."""
    age = {"wheat": 7, "carrots": 7, "potatoes": 7, "beetroots": 3}[crop]; p.sol(0, 0, w-1, d-1, "grass_block[snowy=false]", "dirt"); p.murs(0, 1, 0, w-1, 1, d-1, "oak_fence"); p.box(1, 0, 1, w-2, 0, d-2, "farmland[moisture=7]"); p.box(1, 1, 1, w-2, 1, d-2, f"{crop}[age={age}]")
    for a in range(5, w-1, 9): p.box(a, 0, 1, a, 0, d-2, "water[level=0]"); p.box(a, 1, 1, a, 1, d-2, "air"); [p.set(a, 1, b, "lily_pad") for b in range(3, d-2, 7)]
    c = w//2; c += c % 9 == 5; p.set(c, 1, 0, "oak_fence_gate[facing=north,open=false]"); [(p.set(a, 2, b, "lantern[hanging=false]")) for a in (0, w-1) for b in (0, d-1)]
def paturage(p, r, kind="cow", n=6):
    e = lambda i, k: np.hypot(i, k)
    for i in range(-r-1, r+2):
        for k in range(-r-1, r+2):
            q = e(i, k)
            if q <= r+.5: x, z = p.at(i, k); USED[x-X0, z-Z0] = True; H[x-X0, z-Z0] = p.y; T[x-X0, z-Z0] = pid("grass_block[snowy=false]"); U[x-X0, z-Z0] = pid("dirt"); V[x-X0, z-Z0, p.y+1-Y0:p.y+12-Y0] = 0
            if r-.5 < q <= r+.5: p.set(i, 1, k, "oak_fence"); (i*7+k*3) % 17 == 0 and p.set(i, 2, k, "lantern[hanging=false]")
            elif q < r-.5 and R.random() < .22: p.set(i, 1, k, pick("short_grass", "short_grass", "dandelion", "oxeye_daisy"))
    p.set(0, 1, -r, "oak_fence_gate[facing=north,open=false]"); p.box(-2, 1, 1, 1, 1, 2, "air"); p.box(-2, 1, 1, 0, 1, 1, "water_cauldron[level=3]"); p.set(3, 1, 3, "hay_block[axis=y]"); p.set(4, 1, 3, "hay_block[axis=x]"); p.set(3, 2, 3, "hay_block[axis=x]")
    for _ in range(n): a = R.random()*6.28; q = 3.5+R.random()*(r-6); p.bete(int(q*np.cos(a)), int(q*np.sin(a)), kind)
def taverne(p):
    """La grande taverne, 27 x 17, porche sur la facade, meublee sur deux niveaux."""
    W, D = 27, 17; M = "o:crepi_creme"; p.sol(-3, -7, W+2, D+1, "stone_bricks", "stone_bricks"); p.box(0, 0, 0, W-1, 0, D-1, SOL); p.box(0, 1, 0, W-1, 11, D-1, "air"); p.murs(0, 1, 0, W-1, 10, D-1, M); p.murs(0, 1, 0, W-1, 2, D-1, "stone_bricks")
    for y in (5, 10): p.box(0, y, 0, W-1, y, 0, poutre("x")); p.box(0, y, D-1, W-1, y, D-1, poutre("x")); p.box(0, y, 0, 0, y, D-1, poutre("z")); p.box(W-1, y, 0, W-1, y, D-1, poutre("z"))
    [(p.box(a, 1, b, a, 10, b, POUTRE)) for a in (0, 6, 13, 20, W-1) for b in (0, D-1)]; [p.box(a, 1, b, a, 10, b, POUTRE) for a in (0, W-1) for b in (8,)]; p.box(1, 5, 1, W-2, 5, D-2, SOL)
    for a in (3, 9, 17, 23):
        [fenetre(p, a, y, b, f, fleur="rouge" if y > 5 or f == "south" else None) for y in (2, 7) for b, f in ((0, "north"), (D-1, "south"))]
    for b in (4, 12): [fenetre(p, a, y, b, f, fleur="violette" if y > 5 else None) for y in (2, 7) for a, f in ((0, "west"), (W-1, "east"))]
    p.box(12, 1, 0, 14, 3, 0, "air"); p.box(12, 1, 0, 12, 4, 0, POUTRE); p.box(15, 1, 0, 15, 4, 0, POUTRE); porte(p, 13, 0, double=True); p.box(13, 3, 0, 14, 3, 0, "o:fenetre[facing=north]")
    y = p.pignon(0, 0, W-1, D-1, 10, "o:tuile_rouge", "x", 1, M); 
    for a in (6, 19): p.box(a-1, 11, 1, a+1, 13, 3, M); p.box(a, 11, 1, a, 12, 1, "o:fenetre[facing=north]"); p.pignon(a-1, 1, a+1, 5, 13, "o:tuile_rouge", "z", 1, M, 0)
    from maisons import rives, fleur_sol, haute; rives(p, 0, 0, W-1, D-1, 10, "x"); [p.libre(a, 1, -7, "o:tonneau_"+pick("rouge", "violet")) for a in (0, 4, 8, 19, 23)]; [p.box(a, 1, b, a, int(R.integers(1, 3)), b, pick("barrel[facing=up]", "o:caisse", "o:caisse_pomme", "o:sac")) for a in (-2, -3) for b in (1, 2, 4, 5, 6, 9)]; [fleur_sol(p, a, D) for a in range(0, W)]; [etendard(p, a, 9, 0, 4) for a in (6, 20)]; [p.libre(a, 5, -4, "o:lierre_fleuri[facing=north]") for a in range(-1, W, 3)]
    # porche
    for a in range(-1, W+1, 4): p.box(a if a < W else W-1, 1, -5, a, 3, -5, "spruce_log[axis=y]"); p.set(a, 3, -4, "lantern[hanging=true]") if a % 8 == 3 else None
    p.box(-2, 4, -5, W+1, 4, -5, "spruce_log[axis=x]"); [p.box(-2, 5 if b > -4 else 4, b, W+1, 5 if b > -4 else 4, b, dal("o:tuile_rouge", b in (-5, -4) and False or b % 2 == 0)) for b in (-6, -3, -2, -1)]; p.box(-2, 5, -5, W+1, 5, -4, dal("o:tuile_rouge")); [p.box(a, 1, -5, a+2, 1, -5, "spruce_fence") for a in (0, 4, 16, 20)]; [tablee(p, a, -3) for a in (2, 7, 18, 23)]
    [fenetre(p, a, 2, 0, volets=False) for a in (3, 9, 17, 23)]; lierre(p, 0, 5, 2, 9, W, "east") ; lierre(p, 8, 16, 2, 10, -1, "west", .7); p.signe(11, 1, -7, 8, "sign.onepiecemod.taverne"); p.lampe(9, -7); p.lampe(18, -7)
    # salle : comptoir, bouteilles, cheminee, tables, tapis
    p.box(1, 1, 5, 1, 4, 12, "o:etagere_bouteilles[facing=east]"); p.box(4, 1, 4, 4, 1, 13, "dark_oak_planks"); p.box(4, 2, 4, 4, 2, 13, dal("spruce_planks")); [p.set(5, 1, b, "o:tabouret") for b in range(5, 13, 2)]; p.box(2, 1, 13, 3, 1, 13, "barrel[facing=up]"); p.set(2, 2, 13, "barrel[facing=north]"); p.set(4, 1, 8, "air"); p.set(4, 2, 8, "air"); p.set(1, 1, 4, "@barrel")
    foyer(p, 11, D-3, 1, 4); p.box(12, 1, D-2, 14, 18, D-2, "stone_bricks"); p.box(12, 11, D-1, 14, y+1, D-1, "stone_bricks") if 0 else None; p.set(13, 19, D-2, "campfire[lit=true,facing=north]"); tapis(p, 10, 8, 16, 11); tapis(p, 13, 1, 14, 7)
    [tablee(p, a, b) for a, b in ((8, 4), (17, 4), (21, 4), (18, 8), (22, 8), (18, 12), (22, 12), (8, 12))]; [lustre(p, a, 4, 8, 1) for a in (9, 20)]; p.pend(14, 4, 4, 1); [etendard(p, a, 4, D-1, 2) for a in (8, 18)]; [p.box(a, 4, 1, a, 4, D-2, rond("z")) for a in (6, 13, 20) if a != 13]
    # etage : quatre chambres, et l'escalier
    [p.set(24-i, 1+i, 14, esc("spruce_planks", "west")) for i in range(5)]; [p.box(24-i, 1, 14, 24-i, i, 14, SOL) for i in range(1, 5)]; p.box(20, 5, 14, 24, 5, 14, "air"); p.set(20, 5, 14, esc("spruce_planks", "west")); p.box(20, 6, 13, 25, 6, 13, "spruce_fence"); p.box(1, 6, 8, 19, 9, 8, "o:crepi_blanc"); p.box(1, 6, 11, 11, 9, 11, "o:crepi_blanc") if 0 else None
    for i, a in enumerate((1, 7, 14)): p.box(a+5, 6, 1, a+5, 9, 8, "o:crepi_blanc"); porte(p, a+3, 8, 6, f="north"); p.box(a+3, 8, 8, a+3, 8, 8, "o:crepi_blanc"); lit(p, a+1, 6, 3, "north", "red"); p.set(a+2, 6, 2, "o:table_bois"); p.set(a+2, 7, 2, "candle[candles=1,lit=true]"); p.set(a+4, 6, 1, "chest[facing=south]")
    [p.pend(a, 9, 11, 1) for a in (5, 12, 18, 23)]
# ------------------------------------------------------------------ village des collines
def rives(p, a0, a1, y, b):
    """La rive d'un pignon : du bois brun sous les tuiles, un bout de poutre au faite et aux deux pieds."""
    lo, hi, i = a0, a1, 0; NOEUD = "stripped_spruce_log[axis=z]"
    while lo < hi: p.set(lo, y+i, b, esc("spruce_planks", "west", True) if i else NOEUD); p.set(hi, y+i, b, esc("spruce_planks", "east", True) if i else NOEUD); lo += 1; hi -= 1; i += 1
    if lo == hi: p.set(lo, y+i, b, NOEUD)
def manoir(p):
    """Le manoir : corps central, deux ailes en avant, toits violets, murs blancs, volets et fleurs, cour au nord. L'axe a a=0, 53 x 30 sans la cour."""
    M, T, B = "o:crepi_blanc", "o:tuile_violette", CAL; h = 10; LOG, NOEUD = "spruce_log[axis=y]", "stripped_spruce_log[axis=z]"
    def corps(a0, b0, a1, b1, ax, fen):
        """fen : {facade: positions des fenetres}"""
        p.sol(a0, b0, a1, b1, SOL, "stone_bricks"); p.box(a0, 0, b0, a1, 0, b1, "dark_oak_planks"); p.box(a0, 1, b0, a1, h+1, b1, "air"); p.murs(a0, 1, b0, a1, h, b1, M); p.murs(a0, 1, b0, a1, 1, b1, B); p.box(a0+1, 5, b0+1, a1-1, 5, b1-1, "dark_oak_planks"); p.box(a0+1, h, b0+1, a1-1, h, b1-1, "dark_oak_planks")
        p.box(a0, h, b0, a1, h, b0, "spruce_log[axis=x]"); p.box(a0, h, b1, a1, h, b1, "spruce_log[axis=x]"); p.box(a0, h, b0, a0, h, b1, "spruce_log[axis=z]"); p.box(a1, h, b0, a1, h, b1, "spruce_log[axis=z]")
        p.coins(a0, 2, b0, a1, h, b1, LOG); [p.coins(a0, y, b0, a1, y, b1, NOEUD) for y in (5, h)]
        for f, l in fen.items():
            for v in l:
                for y in (2, 7): fenetre(p, *((v, y, b0 if f == "north" else b1) if f in ("north", "south") else (a0 if f == "west" else a1, y, v)), f, fleur="violette")
        return p.pignon(a0, b0, a1, b1, h, T, ax, 1, M)
    y1 = corps(-22, 14, 22, 26, "x", {"north": (-11, -7, 7, 11), "south": range(-20, 21, 4)})
    for s in (-1, 1):
        a0, a1 = (14, 26) if s > 0 else (-26, -14); cour = (3, 7, 11); y2 = corps(a0, 0, a1, 22, "z", {"north": (a0+3, a1-3), "south": (24*s,), "west": cour if s > 0 else (3, 7, 11, 15, 19), "east": (3, 7, 11, 15, 19) if s > 0 else cour})
        fenetre(p, 20*s, h+3, 0, h=2, volets=False, fleur="violette"); cheminee(p, a0+2 if s < 0 else a1-2, 12, h+1, y2+1, "stone_bricks", True)
        for a in (a0, a1): p.set(a, 1, -1, B); p.box(a, 2, -1, a, h-1, -1, LOG); p.set(a, 5, -1, NOEUD)  # poteaux d'angle en avant du mur
        rives(p, a0, a1, h, -1)
    for s in (-1, 1):  # la noue : partout le plus haut des deux toits, sans trou
        for i in range(13, 28):
            for b in range(13, 28):
                hm, hw = min(b-13, 27-b) if i <= 23 else -1, min(i-13, 27-i) if b <= 23 else -1; 
                if i > 20 and b > 20 and max(hm, hw) >= 0: hm, hw = 27-b, 27-i; n = min(hm, hw); hm, hw = (1, 0) if hm <= hw else (0, 1)  # une croupe au coin
                else: hm = -1 if i > 20 and b <= 20 else hm; hw = -1 if b > 20 and i <= 20 else hw; n = max(hm, hw)
                if n < 0: continue
                a = s*i; p.box(a, h+n+1, b, a, h+9, b, "air"); f = ("south" if b < 20 else "north") if hm >= hw else ("east" if (i < 20) == (s > 0) else "west"); p.set(a, h+n, b, dal(T) if n == 7 else esc(T, f))
    # l'entree : piliers de pierre claire, poteaux, grande baie fleurie, auvent violet
    p.box(-4, 1, 11, 4, 12, 14, M); p.box(-4, 1, 11, 4, 5, 11, B); p.sol(-4, 11, 4, 14, "dark_oak_planks", B); p.box(-4, 0, 11, 4, 0, 14, "dark_oak_planks"); p.box(-3, 1, 12, 3, 4, 14, "air"); p.box(-3, 5, 12, 3, 5, 14, "dark_oak_planks"); p.box(-3, 6, 12, 3, 11, 14, "air"); [porte(p, a, 11, m="dark_oak") for a in (-1, 0, 1)]
    p.pignon(-4, 11, 4, 18, 12, T, "z", 1, M); p.box(-3, 12, 12, 3, 12, 14, "dark_oak_planks")
    for a in (-4, 4): p.box(a, 1, 10, a, 5, 10, B); p.box(a, 6, 10, a, 11, 10, LOG); p.set(a, 6, 10, NOEUD); s = 1 if a > 0 else -1; p.set(a+s, 1, 9, B); p.set(a+s, 2, 9, "o:tonneau_violet"); p.set(a, 1, 9, B); p.set(a, 2, 9, "lantern[hanging=false]")
    rives(p, -4, 4, 12, 10); p.box(-1, 7, 11, 1, 10, 11, "o:fenetre[facing=north]"); [p.box(a, 7, 10, a, 10, 10, "o:volet[facing=north]") for a in (-2, 2)]; p.box(-2, 6, 10, 2, 6, 10, "o:jardiniere_violette[facing=north]"); [p.box(a, 5, 10, a, 8, 10, "o:lierre_fleuri[facing=north]") for a in (-3, 3)]
    for b in (9, 10): [p.set(a, 4, b, dal(T)) for a in (-3, 3)]; [p.set(a, 4, b, dal(T, True)) for a in (-2, 2)]; p.box(-1, 5, b, 1, 5, b, dal(T)); p.box(-1, 4, b, 1, 4, b, dal(SOL, True))
    [p.set(a, 3, 10, esc(SOL, "south", True)) for a in (-3, 3)]; [p.set(a, 3, 10, "lantern[hanging=true]") for a in (-2, 2)]; p.pend(0, 4, 12, 1); p.pend(0, 11, 13, 2)
    for a in (-10, 10):  # les lucarnes
        p.box(a-1, h+1, 14, a+1, h+4, 17, M); p.box(a, h+2, 14, a, h+3, 14, "o:fenetre[facing=north]"); p.pignon(a-1, 14, a+1, 18, h+4, T, "z", 1, M, 1); rives(p, a-1, a+1, h+4, 13); p.set(a, h+1, 13, "o:jardiniere_violette[facing=north]")
    # rez-de-chaussee : hall, grande salle a gauche, cuisine a droite, bibliotheque dans l'aile gauche
    I = "o:crepi_creme"; p.box(-5, 1, 15, -5, 4, 25, I); p.box(6, 1, 15, 6, 4, 25, I); [(p.box(a, 1, 19, a, 3, 20, "air")) for a in (-5, 6)]
    tapis(p, -1, 15, 2, 19, c="purple"); [p.box(-1+i, 1, 24-0, -1+i, 1, 24, "air") for i in ()]; [p.box(a, 1+i, 20+i if 0 else 20+i, a, 1+i, 20+i, esc("dark_oak_planks", "south")) for i in range(5) for a in (0, 1)]; [p.box(a, 1, 20+i, a, i, 20+i, "dark_oak_planks") for i in range(1, 5) for a in (0, 1)]; p.box(0, 5, 20, 1, 5, 24, "air"); p.box(0, 5, 24, 1, 5, 24, esc("dark_oak_planks", "south")); p.box(-1, 6, 20, -1, 6, 24, "dark_oak_fence"); p.box(2, 6, 20, 2, 6, 24, "dark_oak_fence"); p.box(0, 6, 19, 1, 6, 19, "dark_oak_fence"); p.box(0, 6, 25, 1, 9, 25, "air"); p.pend(0, 9, 17, 2); p.pend(-3, 4, 17, 1); p.pend(4, 4, 17, 1)
    foyer(p, -12, 24, 1, 3); p.box(-11, 5, 25, -9, 9, 25, "stone_bricks"); cheminee(p, -10, 25, 6, y1, "stone_bricks", True); p.box(-14, 1, 19, -8, 1, 19, "o:table_bois"); [(p.set(a, 1, 18, "o:tabouret"), p.set(a, 1, 20, "o:tabouret")) for a in range(-14, -7, 2)]; p.set(-11, 2, 19, "candle[candles=4,lit=true]"); [lustre(p, a, 4, 19, 1) for a in (-11,)]; tapis(p, -15, 17, -7, 21, c="purple") if 0 else None
    for b in range(2, 21, 2): p.box(-25, 1, b, -25, 3, b, "bookshelf")
    [p.box(a, 1, b, a, 3, b+3, "bookshelf") for a in (-21, -18) for b in (4, 10)]; p.set(-17, 1, 2, "lectern[facing=south]"); [p.pend(-20, 4, b, 1) for b in (3, 9, 16)]; p.set(-23, 1, 2, "@chest"); p.box(-22, 1, 19, -22, 3, 21, "air"); p.box(-14, 1, 17, -14, 3, 19, "air") if 0 else None
    for q, (a, b) in enumerate(((8, 25), (9, 25), (10, 25), (11, 25), (12, 25), (13, 25))): p.set(a, 1, b, ("furnace[facing=north,lit=false]", "smoker[facing=north,lit=false]", "o:table_bois", "water_cauldron[level=3]", "barrel[facing=up]", "@barrel")[q])
    p.box(9, 1, 19, 11, 1, 20, "o:table_bois"); p.set(10, 2, 19, "o:caisse_pain"); p.set(9, 2, 20, "cake[bites=0]"); p.pend(10, 4, 20, 1); [p.pend(20, 4, b, 1) for b in (3, 9, 16)]; [tablee(p, 18, b, 4) for b in (4, 9, 14)]; [p.box(a, 1, 23 if 0 else 19, a, 3, 20, "air") for a in (14, 22, -14)]
    # etage : chambres violettes
    for s in (-1, 1): c = 20*s; tapis(p, c-3, 5, c+3, 10, 6, "blue"); [lit(p, a, 6, 3, "north", "purple") for a in (c-1, c)]; p.set(c+2, 6, 2, "o:table_bois"); p.set(c+2, 7, 2, "lantern[hanging=false]"); p.box(c-5, 6, 13, c+5, 9, 13, I); p.box(c, 6, 13, c, 7, 13, "air"); porte(p, c, 13, 6, "dark_oak"); p.set(c-4, 6, 2, "chest[facing=south]"); p.box(c+4, 6, 5, c+4, 8, 8, "bookshelf"); p.pend(c, 9, 8, 1); p.pend(c, 9, 17, 1); p.box(14*s, 6, 17, 14*s, 8, 18, "air"); p.box(22*s, 6, 18, 22*s, 8, 19, "air"); lit(p, 10*s, 6, 24, "south", "blue"); lit(p, 12*s, 6, 24, "south", "blue"); p.pend(10*s, 9, 20, 1); tapis(p, 7*s if s > 0 else -13, 18, 13 if s > 0 else -7, 21, 6, "purple")
def pergola(p, n=9):
    for a in range(0, n, 4): [p.box(a, 1, b, a, 3, b, "stripped_spruce_log[axis=y]") for b in (0, 4)]; p.box(a, 4, -1, a, 4, 5, "stripped_spruce_log[axis=z]")
    [p.box(-1, 4, b, n, 4, b, "stripped_spruce_log[axis=x]") for b in (0, 4)]
    for a in range(-1, n+1):
        for b in range(-1, 6): R.random() < .5 and p.libre(a, 5, b, "flowering_azalea_leaves[persistent=true,distance=7]")
def pont_bois(p, n, w=5):
    """Pont en dos d'ane qui part vers le nord sur n blocs."""
    for i in range(n):
        y = int(round(2.4*np.sin(np.pi*i/(n-1)))); y2 = int(round(2.4*np.sin(np.pi*max(0, i-1)/(n-1)))); y3 = int(round(2.4*np.sin(np.pi*min(n-1, i+1)/(n-1)))); p.box(0, y+1, -i, w-1, y+1, -i, "spruce_planks"); 
        if y2 < y: p.box(1, y+1, -i, w-2, y+1, -i, esc("spruce_planks", "north"))
        if y3 < y: p.box(1, y+1, -i, w-2, y+1, -i, esc("spruce_planks", "south"))
        [(p.set(a, y+1, -i, "spruce_log[axis=z]"), p.set(a, y+2, -i, "spruce_fence")) for a in (0, w-1)]
        if i % 6 == 0: [(p.box(a, -4, -i, a, y+1, -i, "spruce_log[axis=y]"), p.set(a, y+3, -i, "lantern[hanging=false]")) for a in (0, w-1)]
