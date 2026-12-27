"""Les maisons et la vie autour : villas du sud a toit bas, maisons de campagne a colombages, cultures aux formes libres, charrettes, puits, linge..."""
from batiments import *
import interieurs as INT
from scipy import ndimage as nd
BOIS = "spruce_planks"; ALLUM = ("allium", "pink_tulip", "poppy", "oxeye_daisy", "azure_bluet", "cornflower", "dandelion", "red_tulip", "white_tulip", "orange_tulip")
def haute(p, a, y, b, n): p.libre(a, y, b, n+"[half=lower]") if n != "sunflower" else p.libre(a, y, b, "sunflower[half=lower]"); p.libre(a, y+1, b, n+"[half=upper]")
def fleur_sol(p, a, b, y=1):
    if R.random() < .3: haute(p, a, y, b, pick("lilac", "peony", "rose_bush", "lilac"))
    else: p.libre(a, y, b, pick(*ALLUM))
def applique(p, a, y, b):  # une lanterne pendue a un bras de bois
    p.libre(a, y+1, b, "stripped_spruce_log[axis=z]"); p.libre(a, y, b, "lantern[hanging=true]")
def fenetre2(p, a, y, b, f="north", fl=None, volets=True, lint=LIS):
    dz = D4[f][1]; p.box(a, y, b, a+1, y+1, b, f"o:fenetre[facing={f}]"); lint and p.box(a, y+2, b, a+1, y+2, b, lint)
    if volets: [p.libre(q, y+j, b+dz, f"o:volet[facing={f}]") for q in (a-1, a+2) for j in (0, 1)]
    if fl: [p.libre(q, y-1, b+dz, f"o:jardiniere_{fl}[facing={f}]") for q in (a, a+1)]
def drape(p, a, y, n, b=-1, f="north"):
    for i in range(n): p.libre(a, y-i, b, f"o:lierre{'_fleuri' if R.random() < .3 else ''}[facing={f}]")
def doux(p, a0, b0, a1, b1, y, m, consoles=True):
    """Un toit bas a quatre pans, epais au bord, avec les bouts de poutres sous l'avant-toit."""
    x0, z0, x1, z1 = a0-1, b0-1, a1+1, b1+1
    if consoles: [p.libre(a, y-1, b, esc(BOIS, f, True)) for a in range(a0, a1+1, 2) for b, f in ((z0, "south"), (z1, "north"))]; [p.libre(a, y-1, b, esc(BOIS, f, True)) for b in range(b0+1, b1, 2) for a, f in ((x0, "east"), (x1, "west"))]
    for a in range(x0, x1+1): p.libre(a, y, z0, esc(m, "south")); p.libre(a, y, z1, esc(m, "north"))
    for b in range(z0+1, z1): p.libre(x0, y, b, esc(m, "east")); p.libre(x1, y, b, esc(m, "west"))
    k = 0
    while a0 <= a1 and b0 <= b1: p.murs(a0, y+1+k//2, b0, a1, y+1+k//2, b1, dal(m, k % 2 == 1)) if (a0 < a1 and b0 < b1) else p.box(a0, y+1+k//2, b0, a1, y+1+k//2, b1, dal(m, k % 2 == 1)); a0 += 1; b0 += 1; a1 -= 1; b1 -= 1; k += 1
    return y+1+k//2
def terrasse(p, a0, b0, a1, b1, y):
    """Un toit plat dont on se sert : parapet, pergola, pots et linge."""
    p.box(a0, y, b0, a1, y, b1, "smooth_stone"); p.murs(a0, y+1, b0, a1, y+1, b1, LIS); [p.set(a, y+1, b0, "spruce_fence") for a in range(a0+2, a1-1)]
    for a, b in ((a0+1, b0+1), (a1-1, b0+1), (a1-1, b1-1)): p.set(a, y+1, b, "o:tonneau_"+pick("rouge", "violet"))
    if b1-b0 >= 6 and a1-a0 >= 5: p.coins(a0+1, y+1, b1-3, a1-1, y+3, b1-1, "spruce_fence"); [p.set(a, y+4, b, pick("oak_leaves[persistent=true,distance=7]", "flowering_azalea_leaves[persistent=true,distance=7]", "stripped_spruce_log[axis=z]")) for a in range(a0+1, a1) for b in range(b1-3, b1)]; p.set(a0+2, y+1, b1-2, "o:table_bois")
    [p.set(a, y+2, b0+3, "o:linge[facing=north]") for a in range(a0+2, a1-1) if R.random() < .7]
def corps(p, a0, a1, d, fl, mur, toit, entree=True, boutique=False, vie=True, plat=False):
    w = a1-a0+1; T_ = 4*fl; p.sol(a0, 0, a1, d-1, SOL, "stone_bricks"); p.box(a0, 1, 0, a1, T_+1, d-1, "air"); p.murs(a0, 1, 0, a1, T_, d-1, mur)
    for a in range(a0, a1+1):  # un soubassement irregulier
        for b in (0, d-1): p.box(a, 1, b, a, 1+(R.random() < .3), b, pick("stone_bricks", "stone_bricks", "mossy_stone_bricks", CAL))
    for b in range(d): [p.box(a, 1, b, a, 1+(R.random() < .3), b, "stone_bricks") for a in (a0, a1)]
    for y in range(2, T_+1):  # chaines d'angle en dents
        for a, s in ((a0, 1), (a1, -1)):
            for b in (0, d-1): p.set(a, y, b, CAL); (y//2) % 2 and p.set(a+s, y, b, CAL)
    for k in range(1, fl+1): p.box(a0+1, 4*k, 1, a1-1, 4*k, d-2, SOL); R.random() < .5 and [p.box(a0, 4*k, b, a1, 4*k, b, LIS) for b in (0, d-1)]
    for _ in range(w*fl//4): p.set(int(R.integers(a0+1, a1)), int(R.integers(3, T_)), 0, CAL) if mur != CAL else None
    n = max(1, w//4); sl = [a0+int((i+.5)*w/n) for i in range(n)]; di = int(R.integers(n)) if entree else -1; fc = pick("rouge", "violette")
    for k in range(fl):
        for i, a in enumerate(sl):
            y = 4*k+2
            if k == 0 and i == di:
                p.box(a-1, 1, 0, a+1, 4, 0, LIS); p.box(a, 1, 0, a, 2, 0, "air")
                if R.random() < .45 and d > 6: p.box(a, 1, 0, a, 3, 0, "air"); p.set(a-1, 3, 0, esc(LIS, "west", True)); p.set(a+1, 3, 0, esc(LIS, "east", True)); p.box(a-1, 1, 1, a+1, 3, 1, mur); porte(p, a, 1); p.set(a, 0, 0, "stone_bricks")  # une porte en retrait sous son arc
                else: porte(p, a, 0); R.random() < .5 and [p.libre(q, 4, -1, esc(toit, "south")) for q in (a-1, a, a+1)]
                applique(p, a+pick(-2, 2) if w > 6 else a-1, 3, -1); vie and p.libre(a+pick(-2, 2), 1, -1, "o:tonneau_"+pick("rouge", "violet"))
            elif k == 0 and boutique and R.random() < .75:
                c = pick("rouge", "bleue", "jaune"); p.box(a-1, 2, 0, a+1, 3, 0, "o:fenetre[facing=north]"); p.box(a-1, 4, 0, a+1, 4, 0, poutre("x"))
                for q in range(a-2, a+3): t = "o:toile_"+(c if (q-a) % 2 == 0 else "blanche"); p.libre(q, 4, -1, dal(t)); p.libre(q, 3, -2, dal(t, True))
                [p.libre(q, 1, -1, "o:caisse_"+pick("pomme", "pain", "legume", "fromage", "poisson")) for q in (a-1, a, a+1)]; p.libre(a+2, 1, -1, "barrel[facing=up]"); p.libre(a, 3, -1, "lantern[hanging=true]") if 0 else None
            elif k and i == n//2 and R.random() < .4 and w >= 7:  # balcon
                bo = R.random() < .6; m = BOIS if bo else LIS; p.box(a-2, 4*k, -2, a+2, 4*k, -1, dal(m, True)); [p.libre(q, 4*k-1, -1, esc(m, "south", True)) for q in (a-2, a, a+2)]; g = "spruce_fence" if bo else "o:calcaire_dalle[type=bottom]"; p.box(a-2, 4*k+1, -2, a+2, 4*k+1, -2, "spruce_fence"); [p.set(q, 4*k+1, -1, "spruce_fence") for q in (a-2, a+2)]; p.box(a, 4*k+1, 0, a, 4*k+2, 0, "air"); porte(p, a, 0, 4*k+1); p.box(a-1, 4*k+3, 0, a+1, 4*k+3, 0, LIS); [p.libre(q, 4*k+1, -3, f"o:jardiniere_{fc}[facing=north]") for q in range(a-1, a+2) if R.random() < .7]
            elif w >= 7 and a+2 <= a1 and a-1 >= a0 and R.random() < .6: fenetre2(p, a, y, 0, fl=fc if R.random() < .75 else None)
            else: fenetre(p, a, y, 0, fleur=fc if R.random() < .7 else None); p.set(a, y+2, 0, LIS)
            if R.random() < .7: fenetre(p, a, y, d-1, "south", fleur=fc if R.random() < .3 else None)
    if d > 6: [fenetre(p, a, 4*k+2, d//2, f) for k in range(fl) for a, f in ((a0, "west"), (a1, "east")) if p.get(a+(-1 if f == "west" else 1), 4*k+2, d//2) <= 1]
    y = T_+1
    if plat: terrasse(p, a0, 0, a1, d-1, y)
    else: e = doux(p, a0, 0, a1, d-1, y, toit); R.random() < .6 and (p.box(a0+2, y, d-3, a0+2, y+3, d-3, "o:crepi_blanc"), p.set(a0+2, y+4, d-3, "campfire[lit=true,facing=north]" if R.random() < .35 else dal("bricks")))
    for a in ((a0, a1) if vie else ()):
        if R.random() < .4: drape(p, a, T_-1, int(R.integers(2, T_-1))); R.random() < .6 and drape(p, a+(1 if a == a0 else -1), T_-1, int(R.integers(1, 5)))
    return sl[di] if entree else None
def plaque(p, a, nom):
    """L'enseigne du metier, a cote de la porte."""
    for s in (1, -1, 2, -2, 3, -3):
        if p.get(a+s, 3, 0) > 3 and p.get(a+s, 3, -1) <= 1 and p.get(a+s, 3, -2) <= 1: p.set(a+s, 3, -1, f"o:enseigne_{nom}[facing=north]"); return
def villa(p, w, d, fl, mur, toit="o:tuile_rouge", boutique=False, murs=None):
    """Une ou deux maisons accolees de hauteurs differentes, comme sur les images du sud."""
    if w >= 11 and fl > 1:
        c = int(R.integers(5, w-5)); g = R.random() < .5; m2 = pick(*(murs or (mur,))); A = (0, c-1, d, fl, mur); B = (c, w-1, max(8, d-pick(0, 0, 1, 2)), fl-1, m2)
        if g: A, B = (c, w-1, d, fl, mur), (0, c-1, max(8, d-pick(0, 0, 1)), fl-1, m2)
        p.sol(0, 0, w-1, d-1, "o:pave_clair", "stone_bricks"); da = corps(p, *A, toit, True, boutique); corps(p, *B, toit, False, boutique, plat=R.random() < .3); db = B[2]
        # une seule maison dedans : le mur du milieu s'ouvre, un pilier et une poutre le remplacent
        piece = lambda q, n: {(a, b) for a in range(q[0]+1, q[1]) for b in range(1, n-1)}; ouvre = {(a, b) for a in (c-1, c) for b in range(2, db-2)}; pil = db//2
        for a, b in ouvre: p.box(a, 1, b, a, 3, b, POUTRE if b == pil else "air"); p.set(a, 4, b, poutre("z"))
        bas = piece(A, A[2]) | piece(B, db) | {q for q in ouvre if q[1] != pil}; hauts = []
        for k in range(1, fl):
            cs = piece(A, A[2])
            if k < fl-1: b = pick(3, db-3); [p.box(a, 4*k+1, b, a, 4*k+2, b, "air") for a in (c-1, c)]; cs |= piece(B, db) | {(c-1, b), (c, b)}
            hauts.append((4*k, cs))
        th = INT.meubler(p, bas, hauts, INT.CITE5); th[2] and plaque(p, da, th[2])
    else:
        da = corps(p, 0, w-1, d, fl, mur, toit, True, boutique, plat=R.random() < .1); cs = {(a, b) for a in range(1, w-1) for b in range(1, d-1)}; th = INT.meubler(p, cs, [(4*k, cs) for k in range(1, fl)], INT.VILLE5, theme=1 if fl == 1 else None); th[2] and plaque(p, da, th[2])
# ------------------------------------------------------------------ la campagne
def rives(p, a0, b0, a1, b1, y, ax, m=BOIS):
    """Une planche de rive epaisse sous le bord des pignons, et le bout du faitage qui depasse."""
    if ax == "x":
        n = (b1-b0+3)//2
        for i in range(n):
            for a in (a0-1, a1+1): p.libre(a, y+i-1, b0-1+i, esc(m, "north", True)); p.libre(a, y+i-1, b1+1-i, esc(m, "south", True))
        for a in (a0-1, a1+1): p.libre(a, y+n-1, (b0+b1)//2, rond("x"))
    else:
        n = (a1-a0+3)//2
        for i in range(n):
            for b in (b0-1, b1+1): p.libre(a0-1+i, y+i-1, b, esc(m, "west", True)); p.libre(a1+1-i, y+i-1, b, esc(m, "east", True))
        for b in (b0-1, b1+1): p.libre((a0+a1)//2, y+n-1, b, rond("z"))
def pans(p, a0, b0, a1, b1, h, mur, bs="stone_bricks", y0=1):
    """Quatre murs a colombages : base de pierre inegale, poteaux, sablieres, ecoincons."""
    p.box(a0, y0, b0, a1, h, b1, "air"); p.murs(a0, y0, b0, a1, h, b1, mur)
    cells = [(a, b) for a in range(a0, a1+1) for b in (b0, b1)]+[(a, b) for b in range(b0, b1+1) for a in (a0, a1)]
    for a, b in cells: p.box(a, y0, b, a, y0+(R.random() < .35), b, pick(bs, bs, "mossy_stone_bricks" if bs == "stone_bricks" else "mossy_cobblestone", "cobblestone"))
    for a in range(a0, a1+1): [p.set(a, h, b, poutre("x")) for b in (b0, b1)]
    for b in range(b0, b1+1): [p.set(a, h, b, poutre("z")) for a in (a0, a1)]
    for a in list(range(a0, a1, 4))+[a1]: [p.box(a, y0, b, a, h, b, POUTRE) for b in (b0, b1)]
    for b in list(range(b0, b1, 4))+[b1]: [p.box(a, y0, b, a, h, b, POUTRE) for a in (a0, a1)]
def fumee(p, a, b, y0, y1, l=1): p.box(a, y0, b, a, y1-2, b+l, "stone_bricks"); p.box(a, y1-1, b, a, y1, b+l, "bricks"); p.set(a, y1+1, b, "campfire[lit=true,facing=north]"); l and p.set(a, y1+1, b+1, dal("bricks")); [p.set(a, y, b+int(R.integers(0, l+1)), pick("cobblestone", "mossy_cobblestone")) for y in range(y0, y1-2, 3)]
def rurale(p, toit=None, mur=None):
    """Maison de campagne en L, 20 x 18 avec son jardin clos (z 0 a 3), son aile a pignon, son porche et sa grange ouverte."""
    toit = toit or pick("o:chaume", "o:chaume", "o:tuile_rouge"); mur = mur or pick(CAL, "o:crepi_creme", "o:crepi_blanc", CAL); w = pick(12, 13, 14); g = R.random() < .5; h = pick(5, 5, 6); D = 17; z = 7; H_ = h+1
    p.sol(0, 4, w-1, D-1, SOL, "cobblestone") if 0 else p.sol(0, z, w-1, D-1, SOL, "cobblestone"); pans(p, 0, z, w-1, D-1, h, mur); p.box(1, h, z+1, w-2, h, D-2, SOL); q = pick(1, 2) if w > 12 else 1; a0, a1 = q, q+6
    e = p.pignon(0, z, w-1, D-1, H_-1, toit, "x", 1, mur, 1); rives(p, 0, z, w-1, D-1, H_-1, "x")
    # l'aile en avant
    p.sol(a0, 4, a1, z, SOL, "cobblestone"); pans(p, a0, 4, a1, z+3, h, mur); p.box(a0+1, h, 5, a1-1, h, z+3, SOL); p.box(a0+1, 1, z, a1-1, h-1, z+3, "air"); p.box(a0, 1, z+1, a0, h-1, z+3, "air"); p.box(a1, 1, z+1, a1, h-1, z+3, "air"); p.pignon(a0, 4, a1, z+3, H_-1, toit, "z", 1, None, 0)
    for i in range(4): p.box(a0+i, h+i, 4, a1-i, h+i, 4, mur if i else poutre("x"))
    rives(p, a0, 4, a1, z+3, H_-1, "z"); c = a0+3; p.set(c, h+1, 4, "o:fenetre[facing=north]"); p.set(c, h+2, 4, "o:fenetre[facing=north]") if h > 5 else None; p.libre(c, h, 3, "o:jardiniere_rouge[facing=north]"); [p.libre(a, h+1, 3, "o:volet[facing=north]") for a in (c-1, c+1)]
    fenetre2(p, c, 2, 4, fl=pick("rouge", "violette"), lint=poutre("x")); applique(p, a0-1, 3, 3); [p.libre(a1+1, y, z-1, "o:lierre[facing=north]") for y in range(1, h)]
    # la porte, son porche sur deux poteaux
    a = a1+3; p.box(a, 1, z, a, 2, z, "air"); porte(p, a, z); p.set(a, 3, z, poutre("x")); [p.box(q, 1, z-3, q, 3, z-3, "spruce_log[axis=y]") for q in (a-1, a+1) if q < w]; [(p.set(q, 4, z-3, dal(toit)), p.set(q, 4, z-2, dal(toit, True)), p.set(q, 5, z-1, dal(toit)) if h > 5 else p.libre(q, 4, z-1, dal(toit, True))) for q in range(a-2, a+3)]; p.libre(a, 3, z-2, "lantern[hanging=true]"); p.libre(a+1, 1, z-1, "o:tonneau_rouge"); p.libre(a-1, 1, z-1, pick("o:tonneau_violet", "o:sac", "barrel[facing=up]"))
    if a+2 < w-1: fenetre(p, a+2, 2, z, volets=False, fleur="violette")
    for b in (z+3, z+7): fenetre(p, w-1, 2, b, "east", fleur="rouge") if R.random() < .5 else fenetre(p, w-1, 2, b, "east"); fenetre(p, 0, 2, b, "west", fleur="violette")
    fenetre2(p, 3, 2, D-1, "south", fl="rouge", lint=None); fenetre2(p, w-5, 2, D-1, "south", lint=None)
    for a_, f in ((0, "west"), (w-1, "east")): p.box(a_, h+1, (z+D-1)//2, a_, h+2, (z+D-1)//2, f"o:fenetre[facing={f}]")
    fumee(p, -1, z+3, 1, e+2); lu = w-4; p.box(lu-1, h+1, z+1, lu+1, h+2, z+2, mur); p.box(lu, h+1, z+1, lu, h+2, z+1, "o:fenetre[facing=north]"); p.pignon(lu-1, z+1, lu+1, z+4, h+3, toit, "z", 1, mur, 0); p.libre(lu, h+3, z+1, mur)
    # dedans : le rez-de-chaussee en L, et le grenier sous le toit
    bas = {(q, b) for q in range(1, w-1) for b in range(z+1, D-1)} | {(q, b) for q in range(a0+1, a1) for b in range(5, z+1)}; gren = set()
    for b in range(z+1, D-1):
        ht = h+1+min(b-z, D-1-b); p.box(1, h+1, b, w-2, ht-1, b, "air")
        if ht-1-h >= 2: gren |= {(q, b) for q in range(1, w-1)}
    p.box(1, h, z+1, w-2, h, D-2, SOL); p.box(a0+1, h, 5, a1-1, h, z, SOL)
    p.box(lu, h+1, z+2, lu, h+2, z+2, "air"); INT.meubler(p, bas, [(h, gren)], INT.RURAL5, sol="stone_bricks", h=h)
    # la grange ouverte sur le cote
    n = 19-w; p.sol(w, z+2, w+n-1, D-2, "coarse_dirt", "cobblestone"); [p.box(w+n-1, 1, b, w+n-1, 2, b, "spruce_log[axis=y]") for b in (z+2, (z+D)//2, D-2)]; p.box(w+n-1, 3, z+1, w+n-1, 3, D-1, "spruce_log[axis=z]")
    for i in range(n+1): k = n-i; p.box(w+i, 3+k//2+(k % 2 == 0)*0, z+1, w+i, 3+k//2, D-1, dal(toit, k % 2 == 1)) if i < n-1 else p.box(w+i, 4 if i == n-1 else 3, z+1, w+i, 4 if i == n-1 else 3, D-1, dal(toit, i != n-1))
    for _ in range(n*3): a, b = int(R.integers(w, w+n-1)), int(R.integers(z+3, D-2)); t = pick("hay_block[axis=y]", "hay_block[axis=x]", "hay_block[axis=z]", "o:sac", "o:caisse_legume", "barrel[facing=up]"); p.libre(a, 1, b, t); t[:3] == "hay" and R.random() < .5 and p.libre(a, 2, b, t)
    # le jardin : cloture basse, allee, massifs et petit potager
    p.sol(0, 0, 19, 6, None, "dirt", use=False) if 0 else None
    a = a1+3
    for q in range(0, 20):
        for b in range(0, z):
            x_, z_ = p.at(q, b); g_ = (x_-X0, z_-Z0)
            if USED[g_]: continue
            H[g_] = p.y; U[g_] = pid("dirt"); T[g_] = pid("dirt_path" if abs(q-a) <= 0 or (abs(q-a) == 1 and R.random() < .5) else "o:aube_soil"); USED[g_] = True
            if b == 0: abs(q-a) > 1 and p.libre(q, 1, b, "oak_fence"); abs(q-a) == 2 and p.libre(q, 2, b, "lantern[hanging=false]")
            elif abs(q-a) <= 1: pass
            elif b < 3 and q < a-2: T[g_] = pid("farmland[moisture=7]"); p.libre(q, 1, b, ("carrots[age=7]", "potatoes[age=7]", "o:tomates", "beetroots[age=3]")[(q//2+b//2) % 4] if q % 5 else "o:tomates")
            elif R.random() < (.75 if b == 3 or q in (0, 19) else .4): fleur_sol(p, q, b)
def grange(p):
    """La grande grange a foin, 15 x 19 : fenil ouvert, portes en croix, tas de bottes."""
    w, d, h = 15, 19, 7; M = BOIS; p.sol(0, 0, w-1, d-1, "coarse_dirt", "cobblestone"); pans(p, 0, 0, w-1, d-1, h, M, "cobblestone"); y = p.pignon(0, 0, w-1, d-1, h, pick("o:tuile_rouge", "o:chaume"), "z", 1, M, 1); rives(p, 0, 0, w-1, d-1, h, "z"); p.box(5, 1, 0, 9, 5, 0, "air"); p.box(5, 6, 0, 9, 6, 0, poutre("x")); p.box(4, 1, 0, 4, 6, 0, POUTRE); p.box(10, 1, 0, 10, 6, 0, POUTRE); [p.box(a, 1, -1, a, 4, -1, "spruce_trapdoor[facing=north,half=bottom,open=true]") for a in (2, 3, 11, 12)]
    p.box(6, 9, 0, 8, 11, 0, "air"); p.box(6, 8, 0, 8, 8, 0, poutre("x")); p.box(7, 13, -2, 7, 13, 0, rond("z")); p.box(7, 11, -2, 7, 12, -2, "chain[axis=y]"); p.set(7, 10, -2, "hay_block[axis=x]"); p.box(1, 7, 8, w-2, 7, d-2, M)
    for a in range(1, w-1):
        for b in range(9, d-1): n = int(R.integers(0, 4)) if not 6 <= a <= 8 else 0; n and p.box(a, 1, b, a, n, b, pick("hay_block[axis=y]", "hay_block[axis=x]")); R.random() < .5 and p.set(a, 8, b, "hay_block[axis=y]")
    [p.pend(7, 6, b, 1) for b in (4, 13)]; [p.set(1, 1, b, "o:sac") for b in (2, 3, 5)]; p.set(13, 1, 2, "composter"); p.set(13, 1, 4, "barrel[facing=up]"); p.set(13, 1, 5, "@barrel")
def charrette(p, foin=None):
    p.box(0, 1, 0, 2, 1, 4, dal(BOIS, True)); [p.set(a, 1, b, "spruce_trapdoor[facing=%s,half=bottom,open=true]" % f) for a, f in ((-1, "west"), (3, "east")) for b in (1, 3)]; p.murs(0, 2, 0, 2, 2, 4, "spruce_fence"); p.box(1, 2, 1, 1, 2, 3, foin or pick("hay_block[axis=z]", "o:caisse_legume", "o:sac", "o:caisse_pomme", "pumpkin")); [p.set(a, 1, -i, "spruce_fence") for a in (0, 2) for i in (1, 2)]; p.set(1, 3, 2, "hay_block[axis=x]") if R.random() < .5 else None
def puits(p): p.murs(-1, 1, -1, 1, 1, 1, pick("stone_brick_wall", "cobblestone_wall")); p.set(0, 0, 0, "water[level=0]"); p.set(0, 1, 0, "air"); p.coins(-1, 2, -1, 1, 3, 1, "spruce_fence"); p.pignon(-1, -1, 1, 1, 4, pick("o:tuile_rouge", "o:chaume"), "x", 1); p.box(0, 2, 0, 0, 4, 0, "chain[axis=y]"); p.set(2, 1, 0, "water_cauldron[level=3]")
def bois_coupe(p): p.box(0, 1, 0, 3, 1, 1, "spruce_log[axis=z]"); p.box(1, 2, 0, 2, 2, 1, "oak_log[axis=z]"); p.set(5, 1, 0, "stripped_oak_log[axis=y]"); p.set(4, 1, 1, "oak_log[axis=y]") if R.random() < .5 else None
def ruches(p): [(p.set(a, 1, 0, dal(BOIS)), p.set(a, 2, 0, "beehive[facing=north,honey_level=5]")) if 0 else p.set(a, 1, 0, "beehive[facing=north,honey_level=5]") for a in (0, 2, 4)]; [fleur_sol(p, a, b) for a in range(-1, 6) for b in (-1, 1, 2) if R.random() < .7]; p.bete(1, 1, "bee", 2); p.bete(3, 1, "bee", 2)
def corde(p, n=6): p.box(0, 1, 0, 0, 2, 0, "spruce_fence"); p.box(n, 1, 0, n, 2, 0, "spruce_fence"); p.box(1, 2, 0, n-1, 2, 0, "o:linge[facing=north]"); p.set(n+1, 1, 0, "composter")
def poulailler(p):
    p.murs(0, 1, 0, 8, 1, 6, "oak_fence"); p.set(4, 1, 0, "oak_fence_gate[facing=north,open=false]"); p.box(1, 1, 4, 4, 2, 6, BOIS); p.box(2, 1, 5, 3, 2, 5, "air"); p.box(2, 1, 4, 2, 1, 4, "air"); p.pignon(1, 4, 4, 6, 3, "o:chaume", "x", 0); p.set(6, 1, 4, "hay_block[axis=y]"); p.set(7, 1, 1, "water_cauldron[level=2]"); [p.bete(a, b, "chicken") for a, b in ((2, 2), (4, 3), (6, 2), (7, 3), (5, 1))]
def meule(p):
    for y, r in ((1, 2), (2, 2), (3, 1), (4, 0)): [p.set(i, y, k, "hay_block[axis=y]") for i in range(-r, r+1) for k in range(-r, r+1) if abs(i)+abs(k) < 2*r or r == 0]
    p.set(0, 5, 0, "spruce_fence")
def banc(p): [p.set(a, 1, 0, esc(BOIS, "south")) for a in (0, 1, 2)]; p.set(-1, 1, 0, "o:tonneau_rouge"); p.set(3, 1, 0, "o:tonneau_violet")
def epouvantail(p, y=1): p.box(0, y, 0, 0, y+1, 0, "spruce_fence"); p.set(0, y+1, 0, "hay_block[axis=y]"); p.set(-1, y+1, 0, "spruce_fence"); p.set(1, y+1, 0, "spruce_fence"); p.set(0, y+2, 0, "carved_pumpkin[facing=%s]" % pick("north", "south", "east", "west"))
def pique_nique(p): tablee(p, 0, 0, 3); p.set(4, 1, 0, "barrel[facing=up]"); p.set(0, 2, 0, "o:caisse_pain") if 0 else None
def filets(p): p.box(0, 1, 0, 0, 3, 0, "spruce_fence"); p.box(5, 1, 0, 5, 3, 0, "spruce_fence"); p.box(1, 2, 0, 4, 3, 0, "o:filet[facing=north]"); p.set(2, 1, 1, "o:caisse_poisson"); p.set(3, 1, 1, "barrel[facing=up]"); p.set(4, 1, -1, "o:caisse_poisson")
def cargaison(p): [p.box(a, 1, b, a, int(R.integers(0, 4)), b, pick("o:caisse", "barrel[facing=up]", "o:sac", "o:caisse_poisson", "o:caisse_legume", "o:caisse")) for a in range(3) for b in range(3)]
def rocher(p): [p.set(i, y, k, pick("cobblestone", "mossy_cobblestone", "stone", "andesite")) for i in range(-1, 3) for y in (0, 1, 2) for k in range(-1, 2) if R.random() < 1.1-.4*y-.2*(abs(i)+abs(k))]
# ------------------------------------------------------------------ les cultures
def planter(cells, kind, bord=None, angle=0., seed=0, gx=None, gz=None):
    """Seme une parcelle de forme quelconque ; cells : masque N x N deja filtre."""
    i, k = np.nonzero(cells); pad = nd.binary_erosion(cells, np.ones((3, 3))); USED[cells] = True; ring = ~pad[i, k]; row = (i*np.cos(angle)+k*np.sin(angle)+2.2*np.sin((i*np.sin(angle)-k*np.cos(angle))/13)).astype(int); herbe = pid("grass_block[snowy=false]"); lab = pid("farmland[moisture=7]"); h = H[i, k]-Y0+1; r = R.random(len(i)); top = np.full(len(i), herbe); v = np.zeros(len(i), np.uint16); v2 = np.zeros(len(i), np.uint16); V[i, k, h] = 0; V[i, k, h+1] = 0; ok = ~ring
    def seme(m, sol, *pl): top[m] = sol; q = np.array([pid(x) for x in pl]); v[m] = q[(r[m]*997 % len(q)).astype(int)]
    if kind == "ble": seme(ok, lab, "wheat[age=7]", "wheat[age=7]", "wheat[age=7]", "o:ble_murs", "wheat[age=6]"); m = ok & (row % 17 == 0); top[m] = pid("dirt_path"); v[m] = 0
    elif kind in ("carrots", "potatoes", "beetroots", "o:tomates"): seme(ok & (row % 3 > 0), lab, kind+{"beetroots": "[age=3]", "o:tomates": ""}.get(kind, "[age=7]")); m = ok & (row % 3 == 0); top[m] = np.where(r[m] < .7, pid("coarse_dirt"), pid("dirt_path"))
    elif kind == "melange": c = ["carrots[age=7]", "wheat[age=7]", "o:tomates", "potatoes[age=7]", "o:lavande", "beetroots[age=3]"]; q = np.array([pid(x) for x in c]); m = ok & (row % 5 > 0); top[m] = lab; v[m] = q[(row[m]//5) % len(c)]; m = ok & (row % 5 == 0); top[m] = pid("dirt_path")
    elif kind == "tournesol": m = ok & (row % 2 == 0) & (r < .9); top[ok] = pid("coarse_dirt"); top[m] = herbe; v[m] = pid("sunflower[half=lower]"); v2[m] = pid("sunflower[half=upper]")
    elif kind == "lavande": m = ok & (row % 3 > 0); top[m] = pid("dirt"); v[m] = pid("o:lavande"); m = ok & (row % 3 == 0); top[m] = pid("coarse_dirt")
    elif kind == "vigne": m = ok & (row % 3 == 0); top[m] = pid("dirt"); v[m] = pid("o:vigne"); q = m & (r < .2); v[q] = pid("spruce_fence")
    elif kind == "citrouille": seme(ok, lab, "pumpkin_stem[age=7]", "pumpkin_stem[age=5]", "melon_stem[age=7]"); m = ok & (r < .17); top[m] = pid("dirt"); v[m] = np.where(r[m] < .12, pid("pumpkin"), pid("melon")); m = ok & (row % 4 == 0); top[m] = pid("coarse_dirt"); v[m] = 0
    elif kind == "jachere": q = np.array([pid(x) for x in ("poppy", "poppy", "cornflower", "oxeye_daisy", "short_grass", "dandelion")]); m = ok & (r < .75); v[m] = q[(r[m]*997 % len(q)).astype(int)]
    elif kind == "foin": m = ok & (r < .35); v[m] = pid("short_grass"); m = ok & (r > .985); v[m] = pid("hay_block[axis=x]"); m = ok & (r > .9) & (r < .93); top[m] = pid("coarse_dirt")
    elif kind in ("pre", "verger"): m = ok & (r < .3); v[m] = pid("short_grass"); m = ok & (r > .3) & (r < .34); v[m] = pid("oxeye_daisy")
    # le tour : cloture, muret, haie ; jamais tout droit, avec des trous sauf autour des betes
    bord = "cloture" if kind == "pre" else bord or pick("cloture", "cloture", "muret", "haie", "rien", "muret"); gap = (np.sin(i/7+seed)+np.sin(k/9+seed*2) > .9) if kind != "pre" else np.zeros(len(i), bool); m = ring & ~gap; f = pid(pick("oak_fence", "spruce_fence")); r9 = r*997 % 1
    if bord == "cloture": v[m] = f; q = m & (r9 < .045); v2[q] = pid("lantern[hanging=false]")
    elif bord == "muret": q = np.array([pid(x) for x in ("cobblestone_wall", "mossy_cobblestone_wall", "stone_brick_wall", "cobblestone_wall")]); v[m] = q[(r9[m]*4).astype(int)]; q = m & (r9 > .97); v2[q] = pid("lantern[hanging=false]")
    elif bord == "haie": v[m] = np.where(r9[m] < .8, pid("oak_leaves[persistent=true,distance=7]"), pid("flowering_azalea_leaves[persistent=true,distance=7]")); q = m & (r9 < .18); v2[q] = pid("oak_leaves[persistent=true,distance=7]")
    m = ring & (v == 0) & (r9 < .6); q = np.array([pid(x) for x in ("allium", "poppy", "short_grass", "oxeye_daisy", "cornflower", "pink_tulip")]); v[m] = q[(r[m]*997 % 6).astype(int)]
    T[i, k] = top; U[i, k] = pid("dirt"); V[i, k, h] = np.where(v > 0, v, 1); a = v2 > 0; V[i[a], k[a], h[a]+1] = v2[a]; c = np.nonzero(ok)[0]
    if not len(c): return
    at = lambda: (lambda j: P(int(i[j])+X0, int(H[i[j], k[j]]), int(k[j])+Z0))(c[int(R.integers(len(c)))])
    if kind == "pre":
        b = pick("cow", "cow", "sheep", "sheep", "pig", "horse"); [at().bete(0, 0, b) for _ in range(min(7, 3+len(c)//110))]; m = P(int(np.median(i))+X0, 0, int(np.median(k))+Z0); m.y = int(H[m.x-X0, m.z-Z0]); cells[m.x-X0, m.z-Z0] and (m.set(0, 1, 0, "water_cauldron[level=3]"), m.set(1, 1, 0, "hay_block[axis=x]"))
    elif kind in ("ble", "carrots", "potatoes", "melange", "citrouille", "beetroots", "o:tomates"): [epouvantail(at()) for _ in range(1+len(c)//500)]
    elif kind == "verger":
        for j in c[(i[c] % 6 == 1) & (k[c] % 6 == 2)]: arbre(P(int(i[j])+X0, int(H[i[j], k[j]]), int(k[j])+Z0), 0, 0, 1, "pomme")
        q = at(); q.libre(0, 1, 0, "o:caisse_pomme"); q.libre(1, 1, 0, "o:caisse_pomme")
    elif kind == "foin": [meule(at()) for _ in range(1+len(c)//220)]
def parcelles(mask, pas, sortes, seed, sentier=2.4, mini=70, garde=1.):
    """Decoupe une zone en parcelles irregulieres (cellules de Voronoi tordues) et les seme."""
    from nature import noise
    x = np.arange(N)[:, None]+X0+0.; z = np.arange(N)[None, :]+Z0+0.; x, z = np.broadcast_arrays(x, z); I_, K_ = np.nonzero(mask); xx, zz = x[I_, K_], z[I_, K_]; wx = xx+pas*.33*noise(xx/pas/1.1, zz/pas/1.1, seed)+3*noise(xx/9, zz/9, seed+1); wz = zz+pas*.33*noise(xx/pas/1.1, zz/pas/1.1, seed+2)+3*noise(xx/9, zz/9, seed+3); gx, gz = np.floor(wx/pas), np.floor(wz/pas); d1 = np.full(len(I_), 1e9); d2 = d1.copy(); best = np.zeros(len(I_), np.int64)
    rr = np.random.default_rng(seed); J1, J2 = rr.random((128, 128)), rr.random((128, 128))
    for a in range(-2, 3):
        for b in range(-2, 3): sx, sz = (gx+a).astype(int), (gz+b).astype(int); px = (sx+.12+.76*J1[sx % 128, sz % 128])*pas; pz = (sz+.12+.76*J2[sx % 128, sz % 128])*pas; d = np.hypot(px-wx, pz-wz); near = d < d1; d2 = np.where(near, d1, np.minimum(d2, d)); best = np.where(near, (sx+500)*1000+sz+500, best); d1 = np.where(near, d, d1)
    keep = d2-d1 > sentier*1.4; n = 0; ids = np.unique(best[keep]); R.shuffle(ids)
    for q in ids:
        if R.random() > garde: continue
        m = np.zeros((N, N), bool); s = keep & (best == q); m[I_[s], K_[s]] = True; lo = (max(0, I_[s].min()-2), max(0, K_[s].min()-2)); hi = (I_[s].max()+3, K_[s].max()+3); sub = m[lo[0]:hi[0], lo[1]:hi[1]]; sub = nd.binary_opening(sub, np.ones((3, 3))); lb, c = nd.label(sub)
        if not c: continue
        sz_ = np.bincount(lb.ravel())[1:]; j = int(sz_.argmax())
        if sz_[j] < mini: continue
        m[:] = False; m[lo[0]:hi[0], lo[1]:hi[1]] = nd.binary_fill_holes(lb == j+1) & ~USED[lo[0]:hi[0], lo[1]:hi[1]]; planter(m, sortes[n % len(sortes)] if R.random() < .7 else pick(*sortes), None, R.random()*3.14, n); n += 1
    return n
