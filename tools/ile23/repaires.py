"""Les quatre grands repaires de l'ile d'automne, la ou les boss viendront : la prison souterraine, le chateau en ruine, la mine d'or, l'arbre colossal. D'apres les images de l'auteur.
Chaque repaire garde une grande arene degagee ; ARENES : (nom, x, y, z, rayon), pour plus tard."""
import json
from lieux import *
RB = np.random.default_rng(2360); hb = lambda q=.5: RB.random() < q; tb_ = lambda L: L[int(RB.integers(len(L)))]; ARENES = []
RG, RS, RM = "o:roc_gris", "o:roc_sombre", "o:roc_moussu"; PG = [f"o:roc_or_{k}" for k in (1, 2, 3, 4)]; LOQ = {"loque_roue": (3, 6), "loque_royale": (11, 15), "loque_arene": (7, 10), "loque_rayee": (2, 6), "loque_petite": (1, 3), "ban_roue": (2, 4), "fissure_a": (1, 2), "fissure_b": (1, 2), "fissure_c": (2, 2), "toile_vieille": (2, 2), "toile_vieille_b": (2, 2), "loque_roi": (3, 7)}
def loque(p, a, y, b, f, n): drap(p, a, y, b, f, n, *LOQ[n])
class Vol:
    """Un bloc d'espace dans le repere d'un crayon : a, y, b en tableaux ; on y taille et on y pose par masques."""
    def __init__(s, p, a0, y0, b0, a1, y1, b1):
        s.p = p; s.a, s.y, s.b = np.meshgrid(np.arange(a0, a1+1), np.arange(y0, y1+1), np.arange(b0, b1+1), indexing="ij"); x, z = p.at(s.a, s.b); s.x, s.z = x, z; s.i, s.k, s.j = x-X0, z-Z0, p.y+s.y-Y0
    def lire(s): return V[s.i, s.k, s.j]
    def mettre(s, m, st): V[s.i[m], s.k[m], s.j[m]] = turned(st, s.p.r, s.p.m)
    def melange(s, m, L, pr=None): t = np.array([turned(q, s.p.r, s.p.m) for q in L]); n = int(m.sum()); V[s.i[m], s.k[m], s.j[m]] = t[RB.choice(len(L), n, p=pr)]
    def bruit(s, c, g): return noise(s.x/c+s.y*.31/c*3, s.z/c+s.y*.47/c*3, g)
def creuser(v, air, murs, ep=2, pr=None):
    """Vide « air » et double la roche autour d'une coque de « ep » blocs (murs : les blocs, tires au sort)."""
    v.mettre(air, "air"); c = nd.binary_dilation(air, np.ones((3, 3, 3)), ep) & ~air; w = v.lire(); v.melange(c & (w == 0), murs, pr); return c
def orner(v, air, feuilles=.16, lianes=.5, grappes=.05, gravier=.03, coul=("rubis", "rubis", "or", "olive"), haut=99):
    """La vie des ruines : feuilles mortes et gravats au sol, lierre aux murs, grappes de feuilles au plafond."""
    w = v.lire(); vide = air & (w <= 1); plein = (w > 1) | (~air & (w == 0)); des = np.zeros_like(air); des[:, 1:] = plein[:, :-1]; r = RB.random(air.shape); sol = vide & des; pr = [pid(q) for q in PALE_]
    sol_ok = np.zeros_like(air); sol_ok[:, 1:] = np.isin(w[:, :-1], pr) | (w[:, :-1] == 0) & np.isin(T[v.i, v.k][:, :-1], pr+[pid("o:litiere_orange"), pid("o:litiere_rouge")]); q = sol & sol_ok; v.melange(q & (r < feuilles), [f"o:feuilles_tombees_{k}[facing={f}]" for k in (1, 2, 3) for f in ("north", "east")]); libre3 = np.zeros_like(vide); libre3[:, :-3] = vide[:, 1:-2] & vide[:, 2:-1] & vide[:, 3:]; m = q & libre3 & (r > 1-gravier); v.melange(m, [f"o:gravats_{k}[facing={f}]" for k in (1, 2, 3) for f in NSEW])
    n = v.bruit(5., 2411); dessus = np.zeros_like(plein); dessus[:, :-1] = plein[:, 1:]; g = np.argwhere(vide & dessus & (r < grappes) & (n > .05) & (v.y < haut)); n1 = v.bruit(6., 2412)
    for i, j, k in g:
        if j < 3 or not vide[i, j-1, k]: continue
        L = int(RB.integers(1, 6)); c = tb_(coul); j2 = j
        while j2 > 0 and j-j2 < L and vide[i, j2-1, k] and v.lire_(i, j2-1, k) <= 1: j2 -= 1
        if j2 < 3 or not vide[i, max(0, j2-3):j2, k].all(): j2 = max(j2+2, j)   # jamais dans la figure
        for y in range(j2, j+1): V[v.i[i, y, k], v.k[i, y, k], v.j[i, y, k]] = pid(f"o:grappe_{c}{'_bout' if y == j2 else ''}[facing=north]")
    for (da, db, f) in ((0, 1, "north"), (0, -1, "south"), (1, 0, "west"), (-1, 0, "east")):   # le mur est du cote (da, db), le lierre regarde a l'oppose ; il tombe surtout du haut des murs
        mur = np.roll(np.roll(np.isin(w, pr), -da, 0), -db, 2); haut_ = np.ones_like(mur); haut_[:, :-1] = ~mur[:, 1:]; q = np.argwhere(vide & mur & (n1 > .30-.3*lianes) & (RB.random(air.shape) < np.where(haut_, .34, .024)*lianes) & (v.y < haut))
        for i, j, k in q:
            if not (0 < i < air.shape[0]-1 and 0 < k < air.shape[2]-1): continue
            c = tb_(("rubis", "rubis", "or", "olive", "olive", "ambre")); L = int(RB.integers(2, 9 if haut_[i, j, k] else 6)); t = 0
            while t < L and j-t >= 0 and vide[i, j-t, k] and mur[i, j-t, k] and v.lire_(i, j-t, k) <= 1: t += 1
            for cote, t2 in ((0, t), (1, t-int(RB.integers(1, 4))), (-1, t-int(RB.integers(1, 5)))):   # une ou deux coulees plus courtes a cote
                i2, k2 = (i+cote, k) if db else (i, k+cote)
                if cote and (hb(.45) or not (0 <= i2 < air.shape[0] and 0 <= k2 < air.shape[2])): continue
                for u in range(t2):
                    if not (vide[i2, j-u, k2] and mur[i2, j-u, k2] and v.lire_(i2, j-u, k2) <= 1): break
                    V[v.i[i2, j-u, k2], v.k[i2, j-u, k2], v.j[i2, j-u, k2]] = turned(f"o:lierre_relief_{c}{'_bout' if u == t2-1 else '_haut' if u == 0 else ''}[facing={f}]", v.p.r, v.p.m)
def rais(p, a, b, y1, y0):
    """Un rai de lumiere, du haut jusqu'au sol, a travers le vide."""
    for y in range(y1, y0-1, -1): p.get(a, y, b) <= 1 and p.set(a, y, b, "o:rai_lumiere_bas[facing=north]" if y == y0 else "o:rai_lumiere[facing=north]")
Vol.lire_ = lambda s, i, j, k: V[s.i[i, j, k], s.k[i, j, k], s.j[i, j, k]]
PALE_ = [PF, PFM, DF, RG, RS, RM, "o:pave_automne", "o:pave_feuilles", PM, PS, "o:ecorce_colosse", "o:ecorce_colosse_x", "o:ecorce_colosse_z", "o:terre_automne"]
def arche(p, c, b0, b1, r, pied, ax="a", y0=0, ep=1.6, m=PF, vide=True, arrondi=True):
    """Une arche en plein cintre dans un mur : le passage est selon b (ax « a ») ou selon a (ax « b ») ; c : le milieu ; r : le demi-passage ; pied : la hauteur des montants."""
    R = int(r+ep+1); S_ = (lambda u, y, w, st: p.set(c+u, y0+y, w, st)) if ax == "a" else (lambda u, y, w, st: p.set(w, y0+y, c+u, st)); f0, f1 = ("west", "east") if ax == "a" else ("north", "south")
    for u in range(-R, R+1):
        for y in range(1, pied+R+1):
            d = np.hypot(u, max(0, y-pied)); 
            for w in range(b0, b1+1):
                if d <= r+.35: vide and S_(u, y, w, "air")
                elif arrondi and d <= r+.95 and y > pied and abs(u) > .5: S_(u, y, w, esc(m, f0 if u < 0 else f1, True))
                elif d <= r+ep: S_(u, y, w, m)
def pilier(p, a, b, y0, y1, r=1, chap=True, m=PF, base=True):
    p.box(a-r, y0, b-r, a+r, y1, b+r, m)
    if base: p.box(a-r-1, y0, b-r, a+r+1, y0, b+r, m); p.box(a-r, y0, b-r-1, a+r, y0, b+r+1, m); [p.set(a+s*(r+1), y0+1, b+t, esc(m, "west" if s > 0 else "east")) for s in (-1, 1) for t in range(-r, r+1)]; [p.set(a+t, y0+1, b+s*(r+1), esc(m, "north" if s > 0 else "south")) for s in (-1, 1) for t in range(-r, r+1)]
    if chap: [p.set(a+s*(r+1), y1, b+t, esc(m, "west" if s > 0 else "east", True)) for s in (-1, 1) for t in range(-r, r+1)]; [p.set(a+t, y1, b+s*(r+1), esc(m, "north" if s > 0 else "south", True)) for s in (-1, 1) for t in range(-r, r+1)]
def rambarde(p, a0, b0, a1, b1, y, m="miel", pas=4, feux=0, sauf=(), etoffe=.10, dehors=None):
    """Un garde-corps droit : un poteau tous les « pas », des lisses entre deux ; feux : un petit feu tous les n poteaux ; dehors : le cote ou pend l'etoffe."""
    n = max(abs(a1-a0), abs(b1-b0)); sa, sb = np.sign(a1-a0), np.sign(b1-b0); k = 0
    for i in range(n+1):
        a, b = a0+sa*i, b0+sb*i
        if (a, b) in sauf: continue
        if i % pas == 0 or i == n: p.set(a, y, b, ob("garde_poteau_"+m)); k += 1; feux and k % feux == 0 and p.set(a, y+1, b, LAN) if 0 else None; feux and k % feux == 0 and p.set(a, y+1, b, "o:lanterne_fort[facing=north]")
        else: p.set(a, y, b, ob("garde_corps_"+m, "north" if sa else "east"))
        if dehors and i % pas == pas//2 and hb(etoffe*3): f = dehors; dx, dz = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}[f]; p.get(a+dx, y, b+dz) <= 1 and p.set(a+dx, y, b+dz, ob("drap_rambarde", f))
def rail(p, a, y, b, sh):
    """Un rail, tourne avec le crayon."""
    T_ = {"north": "east", "east": "south", "south": "west", "west": "north"}
    for _ in range(p.r):
        if sh in ("north_south", "east_west"): sh = "east_west" if sh == "north_south" else "north_south"
        elif sh.startswith("ascending"): sh = "ascending_"+T_[sh[10:]]
        else: q = {T_[c] for c in sh.split("_")}; sh = f"{(q & {'north', 'south'}).pop()}_{(q & {'east', 'west'}).pop()}"
    p.set(a, y, b, f"o:voie_mine[shape={sh}]")
def voie(p, L, y):
    """Une voie qui suit des cases voisines [(a, b)...] ; les virages se font tout seuls."""
    D = {(0, -1): "north", (0, 1): "south", (1, 0): "east", (-1, 0): "west"}
    for i, (a, b) in enumerate(L):
        d = {D[(L[j][0]-a, L[j][1]-b)] for j in (i-1, i+1) if 0 <= j < len(L)}
        if len(d) == 1: d |= {OPP[next(iter(d))]}
        sh = "north_south" if d == {"north", "south"} else "east_west" if d == {"east", "west"} else f"{(d & {'north', 'south'}).pop()}_{(d & {'east', 'west'}).pop()}"; rail(p, a, y, b, sh)
def droite(*P_):
    """Les cases d'une ligne brisee, coin par coin."""
    o = [P_[0]]
    for (a, b), (c, d) in zip(P_, P_[1:]):
        while o[-1] != (c, d): u, v = o[-1]; o.append((u+int(np.sign(c-u)), v) if u != c else (u, v+int(np.sign(d-v))))
    return o
def cadre(p, a0, a1, b, y0, h, m="miel", contre=True, feu=True):
    """Un cadre de mine : deux poteaux ferres, une poutre, deux contrefiches."""
    for a in (a0, a1): p.box(a, y0, b, a, y0+h-1, b, po("y", m)); p.set(a, y0+h-3, b, ob("poutre_ferree_"+m)); p.set(a, y0, b, PF) if hb(.7) else None
    p.box(a0, y0+h, b, a1, y0+h, b, po("x", m)); 
    if contre: [(p.set(a+s, y0+h-2, b, ob("contrefiche_"+m, "west" if s > 0 else "east") if 0 else ob("contrefiche_"+m, "east" if s > 0 else "west")), p.set(a+2*s, y0+h-1, b, ob("contrefiche_"+m, "east" if s > 0 else "west"))) for a, s in ((a0, 1), (a1, -1))]
    feu and p.set((a0+a1)//2, y0+h-1, b, LAP)
def tertre(p, a0, b0, a1, b1, h, graine, herbe=.55):
    """De la roche en colonnes de cubes, posee sur le sol ; h(a, b) : la hauteur voulue au-dessus du crayon."""
    for a in range(a0, a1+1):
        for b in range(b0, b1+1):
            i, k = a//3, b//3; y = int(round(h(i*3+1, k*3+1)+2.6*float(hsh(np.array(i+50), np.array(k+9), graine))-1.3)); x, z = p.at(a, b); q = I(x, z)
            if y < 0 or p.y+y <= H[q]: continue
            y0 = int(H[q])+1-p.y; p.box(a, y0-1, b, a, y, b, RG if (i*7+k*3) % 5 else RM); hb(herbe) and p.set(a, y, b, tb_(["o:gazon_feuilles_roc", "o:mousse_roc", RM, "o:gazon_or_roc"])); USED[q] = True
# ------------------------------------------------------------------------------------------------ la prison
def prison(p, nom="prison"):
    """Les cachots oublies : le portail sous les racines, le couloir des cellules au sol effondre, le puits aux trois galeries, l'arene a la roue."""
    # --- l'entree : le mur de pierre dans la colline, l'arche, les marches, les racines
    USED[p.rect(-20, -8, 20, 8)] = True
    tertre(p, -21, 2, 21, 13, lambda a, b: 15+3*np.cos(a*.31)-max(0, abs(a)-9)*.75+b*.25, 81)
    for a in range(-13, 14):
        t = int(12-abs(abs(a)-4)*.35+2*float(hsh(np.array(a//2+9), np.array(4), 82))-(max(0, abs(a)-8))*.9); p.box(a, 0, 0, a, t, 3, PF); hb(.35) and p.set(a, t+1, 0, dal(PF)); p.box(a, -4, 0, a, -1, 3, PF)
    [p.box(s*u, 0, -1, s*u, (7, 9, 5, 3)[u-6], -1, PF) for s in (-1, 1) for u in (6, 7, 8, 9)]; [p.box(s*u, 0, -2, s*u, (3, 5, 2)[u-6], -2, PF) for s in (-1, 1) for u in (6, 7, 8)]; arche(p, 0, -1, 3, 4.6, 4, ep=2.2); p.box(-4, 0, -1, 4, 0, 3, DF)
    [p.set(a, 10, -2, dal(PF, True)) for a in range(-5, 6)]; [p.box(s*5, y, -1, s*5, y, -1, PF) for s in (-1, 1) for y in range(1, 5)]
    for k in range(3): p.box(-4-k, -1-k, -2-k, 4+k, -1-k, -2-k, PF); [p.set(a, -k, -2-k, esc(PF, "south")) for a in range(-4-k, 5+k)]
    # les racines qui enjambent le portail et descendent a gauche
    R_ = [(-20, 4, 6), (-13, 11, 1), (-7, 13.5, -1), (0, 13, -1.5), (6, 14.5, -1), (12, 12.5, 0), (18, 15, 5)]; R2 = [(-8, 13.5, -1), (-13.5, 10, -2), (-14.5, 5, -3), (-16.5, 1, -5), (-21, -2, -7)]; R3 = [(9, 14, -1), (12, 9, -2), (12.5, 4, -3), (15, -1, -5)]; R4 = [(-12, 11.5, 0), (-15, 7, -2), (-18, 1, -4)]
    for L, g in ((R_, 1.25), (R2, 1.0), (R3, .85), (R4, .8)): racine(p, L, g)
    loque(p, -12, 3, -2 if 0 else -3, "north", "loque_roue") if 0 else (p.box(-11, 1, -2, -7, 11, -1, PF), loque(p, -10, 4, -3, "north", "loque_roue"))
    for s in (-1, 1): p.set(s*3, 5, 0, LAP) if 0 else p.set(s*4, 3, -2 if 0 else 0, LAM+f"[facing={'west' if s > 0 else 'east'}]")
    for a, b, h in ((-9, -4, 2), (-8, -6, 1), (-11, -6, 2), (8, -4, 2), (10, -5, 3), (9, -7, 1), (12, -7, 2), (-14, -7, 1)): p.box(a, -3, b, a+1, h-2, b+1, PF); hb(.5) and p.set(a, h-1, b, dal(PF))
    for a in (8, 11, 14): p.box(a, -3, -9, a, -1, -9, po()); p.set(a, 0, -9, ob("pieu_corde"))
    for a, b, c in ((9, -8, 0), (13, -4, 3), (16, -8, 0), (-13, -9, 0), (-16, -4, 3), (-19, -9, 1), (18, -2, 2), (7, -11, 3), (-9, -7, 0)): x, z = p.at(a, b); planter("buisson", x, z, c)
    for b in range(-20, -4):   # le parvis : des dalles mangees par l'herbe et les feuilles
        for a in range(-6, 7): x, z = p.at(a, b); q = I(x, z); g_ = abs(a)+1.5*float(hsh(np.array(a//2+30), np.array(b//2+30), 84)); g_ < 5 and (T.__setitem__(q, pid(tb_(["o:pave_feuilles", "o:pave_feuilles", "o:pave_feuilles", "o:pave_automne"]))), USED.__setitem__(q, True)); 5 <= g_ < 7.4 and hb(.16) and p.box(a, -3, b, a, -3+int(RB.integers(0, 2)), b, tb_([PF, PFM]))
    # --- le couloir : une voute de pierre, des nervures, douze cellules
    v = Vol(p, -14, -9, 2, 14, 13, 46); A, Y, B = v.a, v.y, v.b; vo = (np.hypot(A, np.maximum(0, Y-5)) <= 5.6) & (Y >= 1) & (B >= 4) & (B <= 45); creuser(v, vo, [PF, PF, PFM], 2); w = v.lire(); v.mettre((np.abs(A) <= 6) & (Y == 0) & (B >= 4) & (B <= 45), DF)
    NER = (5, 12, 19, 26, 33, 40, 45)
    for b in NER:   # une nervure : deux piles de pierre, un poteau de bois devant, l'arc
        for a in range(-6, 7):
            for y in range(1, 13):
                d = np.hypot(a, max(0, y-5))
                if 4.4 < d <= 6.2: p.set(a, y, b, PF if d > 4.95 or y <= 5 else esc(PF, "west" if a < 0 else "east", True) if a else PF)
        for s in (-1, 1): p.box(s*5, 1, b, s*5, 5, b, PF); p.set(s*4, 1, b, esc(PF, "east" if s > 0 else "west")); p.set(s*4, 5, b, esc(PF, "east" if s > 0 else "west", True)); p.set(s*4, 4, b, LAM+f"[facing={'west' if s > 0 else 'east'}]") if (b//7+(s > 0)) % 2 == 0 else p.set(s*4, 3, b, ob("vasque_fort_mur", "west" if s > 0 else "east"))
        if b in (12, 26, 40): [p.box(s*4, 1, b-1, s*4, 6, b-1, po("y", "miel")) for s in (-1, 1)]; [p.set(s*4, 5, b-1, ob("poutre_ferree_miel")) for s in (-1, 1)]; p.box(-4, 7, b-1, 4, 7, b-1, po("x", "miel")); [p.set(s*3, 6, b-1, ob("contrefiche_miel", "west" if s > 0 else "east")) for s in (-1, 1)]; [p.set(a, y, b-1, "o:grosse_chaine[facing=north]") for a in (-1, 2) for y in (6, 5)]; [p.set(a, 4, b-1, ob("chaine_anneau")) for a in (-1, 2)]
    for n_, (b0, b1) in enumerate(zip(NER, NER[1:-1])):
        for s in (-1, 1):
            q = Vol(p, sorted((s*7, s*12))[0]-1, 0, b0, sorted((s*7, s*12))[1]+1, 6, b1); creuser(q, (np.abs(q.a) >= 7) & (np.abs(q.a) <= 12) & (q.b > b0) & (q.b < b1) & (q.y >= 1) & (q.y <= 5) & ((q.y <= 4) | (np.abs(q.b-(b0+b1)/2) < 2.6)), [PF, PFM, RG], 1); p.box(*sorted((s*6, s*12))[:1], 0, b0+1, sorted((s*6, s*12))[1], 0, b1-1, DF); f = "west" if s > 0 else "east"; ouv = (n_+(s > 0)) % 3 == 1; bm = (b0+b1)//2
            for b in range(b0+1, b1):
                p.box(s*6, 1, b, s*6, 4 if b in (b0+1, b1-1) else 5, b, "air"); b in (b0+1, b1-1) and p.set(s*6, 5, b, esc(PF, "north" if b == b0+1 else "south", True))
                for y in range(1, 6):
                    if y == 5 and b in (b0+1, b1-1): continue
                    if ouv and b in (bm, bm+1) and y < 4: continue
                    p.set(s*6, y, b, ob("grille_serrure" if y == 2 and b == bm+2 else "grille_prison", f))
            if ouv: [p.set(s*7, y, bm+2 if 0 else bm-1, ob("grille_serrure" if y == 2 else "grille_prison", "north")) for y in (1, 2, 3)]
            p.set(s*12, 1, b0+1, ob("paillasse", f)); p.set(s*11, 1, b0+1, ob("paillasse_pied", f)); p.set(s*12, 1, b1-1, ob(tb_(["caisse_fort", "tonneau_fort", "gravats_2", "gravats_3"]), f)); hb(.7) and p.set(s*12, 3, bm, ob("fers_mur", f)); hb(.5) and p.set(s*9, 1, b1-1, ob(tb_(["gravats_1", "tabouret_fort", "gravats_3"]))); hb(.4) and loque(p, s*12, 4, b0+2, f, "toile_vieille") if 0 else None; p.set(s*10, 5 if 0 else 4, bm, ob("chaine_anneau"))
            hb(.6) and p.set(s*5, 1, b0+2, ob(tb_(["caisse_fort", "banc_etoffe", "tonneau_fort", "caisse_fort"]), f))
    # le sol effondre, au milieu : on passe a droite et a gauche
    for a in range(-3, 4):
        for b in range(20, 31):
            d = np.hypot(a/3.4, (b-25)/5.4)+.25*float(hsh(np.array(a+20), np.array(b+20), 83))
            if d < 1.: p.box(a, -5, b, a, 0, b, "air"); p.set(a, -6, b, RS); hb(.3) and p.set(a, -5, b, tb_(["o:gravats_1[facing=north]", "o:gravats_3[facing=east]", "o:pierre_tombee_2[facing=north]", RG]))
            elif d < 1.35: hb(.45) and p.set(a, 0, b, dal(DF))
    for a in range(-5, 6):
        for b in range(18, 33):
            for y in range(-5, 0): (p.get(a, y, b) == 0) and any(p.get(a+i, y, b+k) == 1 for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1))) and p.set(a, y, b, tb_([PF, RG, RS]))
    [p.set(0, y, 30, "air") for y in range(-5, 1)]; [p.box(0, -5, b, 0, 0, b, "air") for b in (29, 30)]; p.set(0, -6, 30, RS); p.set(0, -6, 29, RS); [p.set(0, y, 30, "ladder[facing=north]") for y in range(-5, 1)]; [p.set(0, y, 31, PF) for y in range(-5, 1)]
    for a, b, k in ((-4, 9, 1), (4, 16, 2), (-4, 30, 3), (4, 36, 1), (-3, 17, 2)): p.set(a, 1, b, ob(f"pierre_tombee_{k}")) if p.get(a, 1, b) <= 1 else None
    loque(p, 4 if 0 else -5, 3, 22, "east", "loque_petite") if 0 else loque(p, 4, 6, 38, "west", "loque_petite")
    orner(v, vo, .22, .8, .06, .05); [p.set(a, 1, b, "air") for a in range(-5, 6) for b in range(15, 37) if abs(a) > 1 and p.get(a, 1, b) > 1 and re.match("o:(gravats|pierre_tombee|caisse|tonneau|banc)", PAL[p.get(a, 1, b)])]; piece(nom+" couloir", p, 4, 1, 25, 2); piece(nom+" bout du couloir", p, 0, 1, 42, 2)
    # --- le puits aux galeries : trois etages autour de l'eau noire, le jour qui tombe du haut
    G, E1, E0 = 47, -7, -14; v = Vol(p, -26, -23, 44, 26, 13, 88); A, Y, B = v.a, v.y, v.b; bc = 63; sal = (np.abs(A) <= 17) & (B >= 47) & (B <= 79) & (Y >= E0+1) & (Y <= 8); vou = (np.abs(A) <= 17) & (B >= 47) & (B <= 79) & (Y > 8) & (Y <= 8+4*np.sqrt(np.maximum(0, 1-(A/17.5)**2)))
    creuser(v, sal | vou, [PF, PF, PFM], 2); v.mettre((np.abs(A) <= 19) & (B >= 45) & (B <= 81) & (Y == E0), DF)
    bas = (np.abs(A) <= 7) & (np.abs(B-bc) <= 8) & (Y <= E0) & (Y >= -21); creuser(v, bas, [PF, PFM, RS], 1); v.mettre(bas & (Y <= E0-1), "water"); v.mettre((np.abs(A) <= 8) & (np.abs(B-bc) <= 9) & ~((np.abs(A) <= 7) & (np.abs(B-bc) <= 8)) & (Y == E0), PF)
    # le trou de lumiere, jusqu'au ciel
    haut = int(max(H[v.i[:, 0], v.k[:, 0]].max(), 0))-p.y+2; q = Vol(p, -9, 8, 52, 9, haut, 74); d = np.hypot(q.a/7.2, (q.b-bc)/8.2)+.10*q.bruit(3., 2420); air = d < 1-.012*np.maximum(0, q.y-12); creuser(q, air, [RG, RM, RG, PF], 1); trou = air; orner(q, air, 0, 1., .10, 0); x_, z_ = p.at(0, bc); USED[I(x_, z_)[0]-11:I(x_, z_)[0]+12, I(x_, z_)[1]-12:I(x_, z_)[1]+13] = True
    for t in np.arange(0, 6.28, .16):   # la margelle, en haut
        a, b = int(round(np.cos(t)*8.6)), int(round(bc+np.sin(t)*9.6)); x, z = p.at(a, b); y = int(H[I(x, z)])-p.y; p.box(a, y, b, a, y+int(RB.integers(1, 3)), b, tb_([PF, RG, PFM]))
    for y0, nm in ((0, "haut"), (E1, "milieu")):   # les deux galeries de bois
        for a in range(-17, 18):
            for b in range(47, 80):
                if abs(a) > 12 or b < 51 or b > 75: p.set(a, y0, b, PM if (a+b) % 7 else PM); 
        for s in (-1, 1): p.box(s*13, y0-1, 51, s*13, y0-1, 75, po("z", "miel"))
        [p.box(-13, y0-1, b, 13, y0-1, b, po("x", "miel")) for b in (50, 76)]; esq = {(-12-1, b) for b in ((49, 50, 51, 52) if 0 else ())}
        rambarde(p, 13, 51, 13, 75, y0+1, feux=2, dehors="west", etoffe=.12); rambarde(p, -12, 76, 12, 76, y0+1, feux=3, dehors="north", etoffe=.12); rambarde(p, -9 if y0 == 0 else -12, 50, 13, 50, y0+1, feux=3, dehors="south", etoffe=.08); rambarde(p, -13, 53 if y0 == 0 else 51, -13, 75, y0+1, feux=2, sauf={(-13, b) for b in ((58, 59, 60) if y0 else ())}, dehors="east", etoffe=.1)
    PIL = [(s*13, b) for s in (-1, 1) for b in (50, 58 if 0 else 63, 76)]+[(0, 76)]
    for a, b in PIL:
        for y0, y1 in ((E0+1, E1-1), (E1+1, -1), (1, 8)): p.box(a-(a > 0), y0, b-(b > 60), a+(a < 0), y1, b+(b < 60), PF) if a else p.box(-1, y0, b, 0, y1, b+1, PF)
        for y in (E1-2, -2, 8): [p.set(a+(s if a else s), y, b, esc(PF, "east" if s < 0 else "west", True)) for s in (-1, 1) if p.get(a+s, y, b) <= 1]
    for y0 in (E0+1, E1+1): [(p.set(s*13, y0+4, b+t*2, ob("contrefiche_miel", "north" if t < 0 else "south")), p.set(s*13, y0+3, b+t, ob("contrefiche_miel", "north" if t < 0 else "south"))) for s in (-1, 1) for b, t in ((52, 1), (61, -1), (64, 1), (74, -1)) if p.get(s*13, y0+4, b+t*2) <= 1]
    for y0 in (E0, E1):   # les arcs de pierre d'une pile a l'autre, sous chaque galerie
        for s in (-1, 1):
            for b0, b1 in ((51, 63), (64, 76)):
                for b in range(b0, b1+1):
                    u = (b-(b0+b1)/2)/((b1-b0)/2+.6); h = 3+int(round(2.6*np.sqrt(max(0, 1-u*u)))); [p.get(s*13, y0+y, b) <= 1 and p.set(s*13, y0+y, b, PF) for y in (h, h+1) if y0+y < y0+6 and not (s < 0 and y0+y < y0+4)]
        for a in range(-12, 13): u = ((a+6 if a < 0 else a-6))/6.8; h = 3+int(round(2.6*np.sqrt(max(0, 1-u*u)))); [p.get(a, y0+y, 76) <= 1 and p.set(a, y0+y, 76, PF) for y in (h, h+1) if y < 6]
    # les cachots derriere les galeries : une arche, une grille, un lit
    for y0 in (E0, E1, 0):
        L = [(s, b) for s in (-1, 1) for b in (53, 63, 73)]
        for s, b in L:
            q = Vol(p, sorted((s*19, s*23))[0]-1, y0, b-3, sorted((s*19, s*23))[1]+1, y0+5, b+3); creuser(q, (np.abs(q.a) >= 19) & (np.abs(q.a) <= 23) & (np.abs(q.b-b) <= 2) & (q.y > y0) & (q.y <= y0+4), [PF, PFM, RG], 1); p.box(*sorted((s*18, s*23))[:1], y0, b-2, sorted((s*18, s*23))[1], y0, b+2, DF); arche(p, b, *sorted((s*18, s*18)), 2, 2, "b", y0, 1.6); f = "west" if s > 0 else "east"; ou = (b+y0+s) % 5 == 0
            for c in range(-2, 3):
                for y in range(1, 5):
                    if np.hypot(c, max(0, y-2)) <= 2.35 and not (ou and c in (0, 1) and y < 4): p.set(s*18, y0+y, b+c, ob("grille_serrure" if y == 2 and c == 1 else "grille_prison", f))
            p.set(s*23, y0+1, b-2, ob("paillasse", f)); p.set(s*22, y0+1, b-2, ob("paillasse_pied", f)); p.set(s*23, y0+1, b+2, ob(tb_(["tonneau_fort", "caisse_fort", "gravats_3"]), f)); p.set(s*23, y0+3, b, ob("fers_mur", f)); p.set(s*17, y0+3, b-4, LAM+f"[facing={f}]"); p.set(s*17, y0+3, b+4, LAM+f"[facing={f}]") if b == 73 else None
    # l'escalier de pierre : du haut au milieu, du milieu en bas, le long du mur de droite
    for k in range(7):
        for a in (-12, -11, -10): p.box(a, E0+1, 52+k, a, -1-k, 52+k, PF); p.set(a, -k, 52+k, esc(PF, "north")); p.box(a, 1-k, 52+k, a, 5-k, 52+k, "air")
        p.box(-9, E0+1, 52+k, -9, -k, 52+k, PF); p.set(-9, 1-k, 52+k, ob("garde_poteau_miel") if k % 3 == 0 else PF); k % 3 and p.set(-9, 1-k, 52+k, dal(PF))
    p.box(-12, 0, 51, -9, 0, 51, DF); p.box(-12, E0+1, 51, -9, -1, 51, PF); p.box(-13, 1, 51, -10, 4, 52, "air"); p.box(-13, 0, 51, -13, 0, 52, PM); p.box(-12, 1, 50, -10, 4, 50, "air"); p.set(-9, 1, 50, ob("garde_poteau_miel"))
    p.box(-12, E0+1, 59, -9, E1-1, 60, PF); p.box(-12, E1, 59, -9, E1, 60, DF); p.box(-12, E1+1, 59, -10, E1+5, 60, "air"); [p.set(-9, E1+1, b, ob("garde_poteau_miel")) for b in (59, 60)]; p.box(-13, E1+1, 58, -13, E1+3, 60, "air")
    for k in range(7):
        for a in (-12, -11, -10): p.box(a, E0+1, 61+k, a, E1-1-k, 61+k, PF); p.set(a, E1-k, 61+k, esc(PF, "north")); p.box(a, E1+1-k, 61+k, a, E1+5-k, 61+k, "air")
        p.box(-9, E0+1, 61+k, -9, E1-k, 61+k, PF); p.set(-9, E1+1-k, 61+k, ob("garde_poteau_miel") if k % 3 == 0 else dal(PF))
    for a, b, y, n in ((16, 49, E0+1, "tonneau_fort"), (15, 48, E0+1, "caisse_fort"), (16, 48, E0+1, "caisse_fort"), (16, 48, E0+2, "tonneau_fort"), (-16, 78, E0+1, "tonneau_fort"), (-15, 78, E0+1, "tonneau_fort"), (-16, 77, E0+1, "caisse_fort"), (-16, 78, E0+2, "caisse_fort"), (16, 78, E0+1, "caisse_fort"), (16, 58, 1, "tonneau_fort"), (16, 59, 1, "caisse_fort"), (-16, 68, 1, "caisse_fort"), (-16, 48, E1+1, "tonneau_fort"), (16, 68, E1+1, "tonneau_fort"), (15, 48, E1+1, "caisse_fort")): p.get(a, y, b) <= 1 and p.set(a, y, b, ob(n))
    loque(p, 17 if 0 else 16, -5 if 0 else 2, 57, "west", "loque_roue") if 0 else loque(p, 17, 2, 57, "west", "loque_roue"); loque(p, 6, 2, 79, "north", "loque_roue"); loque(p, -9, 2, 79, "north", "loque_roue"); [p.set(a, -1, b, ob("guirlande_corde", f)) for a, b, f in ((12, 56, "west"), (12, 70, "west"), (6, 75, "north"))]
    for a, b in ((-3, 60), (3, 62), (-1, 66), (4, 67), (-4, 64), (1, 58)): rais(p, a, b, 24, E0)
    p.box(-2, 0, 45, 2, 0, 47, DF); arche(p, 0, 45, 46, 4, 4, y0=0); piece(nom+" galerie haute", p, 15, 1, 66, 1); piece(nom+" galerie du milieu", p, 15, E1+1, 66, 1); piece(nom+" fond du puits", p, 12, E0+1, 63, 2); piece(nom+" escalier", p, -15, E1+1, 60, 2)
    # --- l'arene a la roue : une rotonde, huit piles, l'estrade, la grande banniere en loques
    R, c = 19, 107; v = Vol(p, -26, E0-2, 77, 26, E0+26, 134); A, Y, B = v.a+.5, v.y-E0, v.b-c+.5; d = np.hypot(A, B); dome = (Y >= 1) & (d <= R+.4) & (Y <= 9+13*np.sqrt(np.maximum(0, 1-(d/(R+1))**2))); pas = (np.abs(v.a) <= 3) & (v.b >= 79) & (v.b <= c-R+2) & (Y >= 1) & (np.hypot(v.a, np.maximum(0, Y-4)) <= 3.4)
    creuser(v, dome | pas, [PF, PF, PFM], 2); v.mettre((Y == 0) & (d <= R+1) | (Y == 0) & (np.abs(v.a) <= 3) & (v.b >= 79) & (v.b <= c-R+2), DF); v.mettre((Y == 0) & (d < 11.98), "o:mosaique_roue"); arche(p, 0, 80, 81, 3, 4, y0=E0); arche(p, 0, c-R-1, c-R, 3, 4, y0=E0)
    for k in range(8):   # les huit piles, leurs arcs, les niches sombres derriere
        t = k*np.pi/4+np.pi/8; a, b = int(round(np.cos(t)*14.4-.5)), int(round(c+np.sin(t)*14.4-.5)); pilier(p, a, b, E0+1, E0+11, 1); hb(.8) and [loque(p, a, E0+int(RB.integers(4, 7)), b-2, "north", tb_(["fissure_a", "fissure_b"])) if b > c else loque(p, a, E0+5, b+2, "south", "fissure_b")]
        q_ = Vol(p, a-1, E0+12, b-1, a+1, E0+24, b+1); w = q_.lire(); q_.mettre(w <= 1, PF)
        t2 = t+np.pi/4; a2, b2 = np.cos(t2)*14.4-.5, c+np.sin(t2)*14.4-.5
        for u in np.linspace(0, 1, 40):   # l'arc d'une pile a l'autre
            x, z = a+(a2-a)*u, b+(b2-b)*u; h = 11+3.4*np.sqrt(max(0, 1-(2*u-1)**2)); [p.set(int(round(x))+i, E0+y, int(round(z))+j, PF) for y in range(int(round(h)), int(round(h))+2) for i in (0, 1) for j in (0, 1) if p.get(int(round(x))+i, E0+y, int(round(z))+j) == 1]
        t = k*np.pi/4
        if k in (0, 1, 3, 4, 5, 7):
            for s in np.arange(R-1, R+4, .5):
                for u in np.arange(-2, 2.01, .5):
                    x, z = int(round(np.cos(t)*s-np.sin(t)*u-.5)), int(round(c+np.sin(t)*s+np.cos(t)*u-.5)); hh = 4+int(round(np.sqrt(max(0, 5-u*u)))); s < R+3.1 and p.box(x, E0+1, z, x, E0+hh, z, "air"); p.set(x, E0, z, DF)
            q_ = Vol(p, int(np.cos(t)*21)-5, E0, int(c+np.sin(t)*21)-5, int(np.cos(t)*21)+5, E0+9, int(c+np.sin(t)*21)+5); w = q_.lire(); m = nd.binary_dilation(w == 1, np.ones((3, 3, 3))) & (w == 0); q_.melange(m, [PF, PFM, RS])
            x, z = int(round(np.cos(t)*(R+1.6)-.5)), int(round(c+np.sin(t)*(R+1.6)-.5)); p.set(x, E0+1, z, ob(tb_(["gravats_3", "gravats_2", "tonneau_fort", "caisse_fort"])))
    for b in range(6):   # l'estrade
        for a in range(-9, 9):
            z = c+10+b*1; l = 8-b//2; 
            if -l-1 <= a <= l: p.box(a, E0+1, z, a, E0+max(0, b), z, PF); b < 5 and p.set(a, E0+1+b, z, esc(PF, "south") if not -4 <= a <= 3 else ob("marche_tapis_"+("droite" if a == -4 else "gauche" if a == 3 else "trouee" if hb(.12) else "milieu"), "north"))
    p.box(-7, E0+1, c+15, 6, E0+5, c+R, PF); d2 = [(a, b) for a in range(-7, 7) for b in range(c+15, c+R+1)]; [p.set(a, E0+5, b, DF) for a, b in d2]; p.box(-7, E0+6, c+15, 6, E0+15, c+17, "air")
    [p.set(a, E0+6, b, f"o:tapis_fort_{'b' if a in (-4, 3) else 'c'}[facing={'east' if a == 3 else 'west' if a == -4 else 'north'}]") for a in range(-4, 4) for b in range(c+15, c+18)]; [p.set(a, E0+1, b, f"o:tapis_fort_{'b' if a in (-4, 3) else 'c'}[facing={'east' if a == 3 else 'west' if a == -4 else 'north'}]") for a in range(-4, 4) for b in (c+9,) if hb(.8)]
    p.box(-9, E0+6, c+18, 8, E0+19, c+18, PF); loque(p, -4, E0+6, c+17, "north", "loque_arene"); [loque(p, a, E0+8, c+17, "north", "loque_rayee") for a in (-7, 5)] if 0 else [loque(p, a, E0+8, c+16 if 0 else c+17, "north", "loque_rayee") for a in (-6, 4)]
    for a, b in ((-11, c-7), (10, c-7), (-11, c+8), (10, c+8)): p.set(a, E0+1, b, ob("socle_fort")); p.set(a, E0+2, b, ob("socle_fort_haut")); p.set(a, E0+3, b, ob("vasque_fort"))
    for a, b in ((-9, c-13), (8, c-13), (-16, c), (15, c), (-8, c+14), (7, c+14)): p.set(a, E0+4 if abs(a) < 15 else E0+1, b, LAN) if 0 else None
    for t in (np.pi/8*k for k in (1, 3, 5, 7, 9, 11, 13, 15)): a, b = int(round(np.cos(t)*17.8-.5)), int(round(c+np.sin(t)*17.8-.5)); p.get(a, E0+1, b) <= 1 and (p.set(a, E0+1, b, PF), p.set(a, E0+2, b, LAN))
    RAIS = []
    for t, r_ in ((.75, 9), (2.4, 9), (3.9, 9), (5.6, 9)):   # quatre puits de jour dans la voute
        a, b = int(round(np.cos(t)*r_)), int(round(c+np.sin(t)*r_)); RAIS.append((a, b)); x, z = p.at(a, b); y1 = int(H[I(x, z)[0]-4:I(x, z)[0]+5, I(x, z)[1]-4:I(x, z)[1]+5].max())-p.y+1; q = Vol(p, a-4, E0+16, b-4, a+4, y1, b+4); air = np.hypot(q.a-a, q.b-b)+.7*q.bruit(2.5, 2422+int(t*9)) < 2.7; creuser(q, air, [RG, RM, PF], 1); orner(q, air, 0, 1.3, .22, 0); USED[I(x, z)[0]-5:I(x, z)[0]+6, I(x, z)[1]-5:I(x, z)[1]+6] = True
        for u in np.arange(0, 6.28, .3): i, j = int(round(a+np.cos(u)*3.6)), int(round(b+np.sin(u)*3.6)); x, z = p.at(i, j); y = int(H[I(x, z)])-p.y; p.box(i, y, j, i, y+int(RB.integers(1, 3)), j, tb_([PF, RG, PFM]))
    for _ in range(26):
        t, s = RB.random()*6.28, RB.uniform(13, 18); a, b = int(round(np.cos(t)*s)), int(round(c+np.sin(t)*s)); p.get(a, E0+1, b) <= 1 and abs(a) > 4 and p.set(a, E0+1, b, tb_([dal(PF), PF, ob("pierre_tombee_1"), ob("pierre_tombee_2", "east"), ob("gravats_3"), dal(PFM)]))
    orner(v, dome | pas, .10, .8, .035, .03); piece(nom+" arene", p, 0, E0+1, c, 3); piece(nom+" estrade", p, 0, E0+6, c+16, 2); x, z = p.at(0, c); ARENES.append((nom, x, p.y+E0+1, z, 13))
    p.set(-1, E0+6, c+16, "o:serrure_geolier[clefs=0,cote=false,facing=north]"); p.set(0, E0+6, c+16, "o:serrure_geolier[clefs=0,cote=true,facing=north]"); [p.set(a, y, b, f"o:crochet_clef[facing={f},lit=true]") for a, y, b, f in ((-12, 2, 38, "east"), (-23, E1+2, 64, "east"), (23, E0+2, 74, "west"))]   # world/Cachots.java
    for a, b in RAIS: rais(p, a, b, E0+34, E0+1)
    v = Vol(p, -20, -4, -8, 20, 18, 3); w = v.lire(); orner(v, (w <= 1) & (v.j > H[v.i, v.k]), .25, 1.4, .10, .03)
def racine(p, L, g):
    """Une grosse racine noueuse, le long d'une ligne brisee."""
    L = np.array(L, float); s = np.r_[0, np.cumsum(np.hypot(np.hypot(*np.diff(L[:, [0, 2]], axis=0).T), np.diff(L[:, 1])))]; n = int(s[-1]*2)+1
    for t in np.linspace(0, s[-1], n):
        a, y, b = (np.interp(t, s, L[:, k]) for k in range(3)); t2 = min(s[-1], t+1); da, dy, db = (np.interp(t2, s, L[:, k])-v for k, v in zip(range(3), (a, y, b))); w = g*(1-.35*t/s[-1])+.25*np.sin(t*1.3); ax = "y" if abs(dy) > max(abs(da), abs(db)) else "a" if abs(da) >= abs(db) else "b"; m = "o:ecorce_colosse" if ax == "y" else "o:ecorce_colosse_x" if (ax == "a") == (p.r % 2 == 0) else "o:ecorce_colosse_z"
        for i in range(-2, 3):
            for j in range(-2, 3):
                for k in range(-2, 3):
                    if i*i+j*j+k*k <= w*w+.3: p.set(int(round(a))+i, int(round(y))+j, int(round(b))+k, m)
class Geant:
    """Un tres grand arbre, voxel par voxel : des tubes d'ecorce (le fil du bois suit la branche) et des nuages de feuilles."""
    def __init__(s, x, y, z, R, haut, graine, bas=6):
        s.x, s.y, s.z, s.R, s.bas = x, y, z, R, bas; s.r = np.random.default_rng(graine); s.b = np.zeros((2*R+1, 2*R+1, haut+bas), np.uint8); s.f = np.full(s.b.shape, -1, np.int8); s.vide = np.zeros(s.b.shape, bool)
    def tube(s, L, rayons, cretes=0., pas=.6):
        """L : les points (x, y, z) depuis le pied ; rayons : l'epaisseur a chaque point."""
        L = np.array(L, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; n = max(2, int(d[-1]/pas)); T_ = np.linspace(0, d[-1], n); P_ = np.stack([np.interp(T_, d, L[:, k]) for k in range(3)], 1); P_ = np.stack([nd.gaussian_filter1d(P_[:, k], 3, mode="nearest") for k in range(3)], 1) if n > 12 else P_; r = np.interp(T_, d, rayons)
        for i in range(n):
            q = P_[min(n-1, i+2)]-P_[max(0, i-2)]; ax = 1 if abs(q[1]) > 1.05*max(abs(q[0]), abs(q[2])) else 2 if abs(q[0]) >= abs(q[2]) else 3; w = r[i]*(1+.10*np.sin(i*.37)); e = int(w)+2; c = np.rint(P_[i]).astype(int); g = np.arange(-e, e+1); A, B, Y = np.meshgrid(g, g, g, indexing="ij"); fx, fy, fz = P_[i]-c
            m = (A-fx)**2+(B-fz)**2+(Y-fy)**2 <= w*w+cretes*w*np.sin(5*np.arctan2(B-fz, A-fx)+i*.05); a, b, y = A[m]+c[0]+s.R, B[m]+c[2]+s.R, Y[m]+c[1]+s.bas; k = (a >= 0) & (a < s.b.shape[0]) & (b >= 0) & (b < s.b.shape[1]) & (y >= 0) & (y < s.b.shape[2]); s.b[a[k], b[k], y[k]] = ax
        return P_
    def nuage(s, x, y, z, R, h, c=0, bosses=None):
        """Une masse de feuilles : le dessus en domes, le dessous presque plat, le bord decoupe."""
        L = [(x, y, z, R, h)]+[(x+np.cos(a)*R*q, y+s.r.uniform(-.8, h*.35), z+np.sin(a)*R*q, R*s.r.uniform(.36, .52), h*s.r.uniform(.6, .9)) for a, q in ((s.r.random()*6.28, s.r.uniform(.55, .9)) for _ in range(int(3+R*.55) if bosses is None else bosses))]
        for u, v, w, r, hh in L:
            e, k_ = int(r)+2, int(hh)+2; cu, cv, cw = int(round(u)), int(round(v)), int(round(w)); A, B, Y = np.meshgrid(np.arange(-e, e+1), np.arange(-e, e+1), np.arange(-k_, k_+1), indexing="ij"); d = (A/r)**2+(B/r)**2+(Y/np.where(Y >= 0, hh, max(.9, hh*.30)))**2; m = d < .82+.36*s.r.random(d.shape); a, b, y_ = A[m]+cu+s.R, B[m]+cw+s.R, Y[m]+cv+s.bas; k = (a >= 0) & (a < s.b.shape[0]) & (b >= 0) & (b < s.b.shape[1]) & (y_ >= 0) & (y_ < s.b.shape[2]); s.f[a[k], b[k], y_[k]] = c
    def pose(s, pend=.20):
        """Ecrit l'arbre dans l'ile ; des feuilles pendent sous la couronne."""
        f = s.f; q = (f[:, :, 1:] >= 0) & (f[:, :, :-1] < 0) & (s.b[:, :, :-1] == 0) & (s.r.random(f[:, :, 1:].shape) < pend); f[:, :, :-1][q] = f[:, :, 1:][q]; i0, k0, j0 = s.x-s.R-X0, s.z-s.R-Z0, s.y-s.bas-Y0; n = f.shape; i1, k1 = min(N, i0+n[0]), min(N, k0+n[1]); j1 = min(NY, j0+n[2]); W = V[i0:i1, k0:k1, j0:j1]; b, f, v = (q[:i1-i0, :k1-k0, :j1-j0] for q in (s.b, f, s.vide)); y = np.arange(j0, j1)[None, None]; sol = y <= H[i0:i1, k0:k1][..., None]
        E_ = np.array([0]+[pid("o:ecorce_colosse"+q) for q in ("", "_x", "_z")]); m = (b > 0) & ~v & ~(sol & (y < H[i0:i1, k0:k1][..., None]-2)); W[m] = E_[b[m]]; F_ = np.array([pid(q) for q in FE]); m = (f >= 0) & (b == 0) & ~v & ~sol & (W <= 1); W[m] = F_[f[m]]; m = v & (W > 1) & ~sol; W[m] = 0; return i0, k0, j0
# ------------------------------------------------------------------------------------------------ le chateau en ruine
def mur_ruine(p, axe, c, ep, u0, u1, hf, baies=(), y0=0, dy=-3, m=PF, bris=.16):
    """Un pan de mur casse. axe « b » : il suit b, a l'abscisse c ; axe « a » : il suit a. hf(u) : sa hauteur. baies : (milieu, demi-largeur, montant, seuil, meneau)."""
    S_ = (lambda u, y, w, st: p.set(w, y0+y, u, st)) if axe == "b" else (lambda u, y, w, st: p.set(u, y0+y, w, st)); G_ = (lambda u, y, w: p.get(w, y0+y, u)) if axe == "b" else (lambda u, y, w: p.get(u, y0+y, w)); f0, f1 = ("north", "south") if axe == "b" else ("west", "east")
    for u in range(u0, u1+1):
        j = float(hsh(np.array(u//2+40), np.array(c+60), 91)); j2 = float(hsh(np.array(u//5+40), np.array(c+60), 92)); h = int(round(hf(u)*(1-bris*1.4*j2)+2.4*j-1.2))
        for w in range(c, c+ep):
            h2 = h-(1 if ep > 1 and w != c and j > .6 else 0)
            for y in range(dy, h2+1): S_(u, y, w, m)
            h2 > 1 and j < .22 and S_(u, h2+1, w, dal(m))
    for uc, r, pied, seuil, men in baies:
        R = int(r+2)
        for u in range(int(uc-R), int(uc+R)+2):
            if not u0 <= u <= u1: continue
            for y in range(seuil+1, seuil+pied+R+2):
                d = np.hypot(u-uc, max(0, y-seuil-pied))
                for w in range(c, c+ep):
                    if d <= r+.35: S_(u, y, w, "air")
                    elif d <= r+.9 and y > seuil+pied and G_(u, y, w) > 1: S_(u, y, w, esc(m, f0 if u < uc else f1, True))
                    elif d <= r+1.5 and y > seuil+pied and hb(.86) and hf(int(u)) > seuil+pied-1: S_(u, y, w, m)
        for w in (c-1, c+ep): [S_(u, seuil, w, dal(m, True)) for u in range(int(np.ceil(uc-r))-1, int(uc+r)+2) if u0 <= u <= u1 and seuil > 0 and G_(u, seuil, w) <= 1 and G_(u, seuil, c) > 1]
        if men:   # les meneaux de bois, en partie casses
            w = c+ep//2; L = [int(uc)] if r < 2.2 else [int(np.floor(uc-1)), int(np.ceil(uc+1))]
            for u in L:
                fin = seuil+pied+int(r) if hb(.7) else seuil+int(RB.integers(2, pied+1))
                for y in range(seuil+1, fin+1): G_(u, y, w) == 1 and S_(u, y, w, ob("meneau_casse" if y == fin and fin < seuil+pied+int(r) else "meneau", "north" if axe == "a" else "east"))
            for y in (seuil+pied//2+1, seuil+pied+1):
                for u in range(int(np.ceil(uc-r-.3)), int(uc+r+.3)+1): G_(u, y, w) == 1 and hb(.8) and S_(u, y, w, po("x" if axe == "a" else "z")) if 0 else (G_(u, y, w) > 1 and u in L and "meneau" in PAL[G_(u, y, w)] and S_(u, y, w, ob("meneau_croix", "north" if axe == "a" else "east")))
def tour_ruine(p, a, b, r, h, casse=.35, toit_=None, y0=0, fond=-8, graine=1, porte=None, dalles=(6, 12, 18, 24)):
    """Une tour a pans coupes, eventree en haut ; toit_ « or » : un reste de toit dore, « touffe » : un buisson a la cime."""
    dedans = lambda i, k, q: abs(i) <= q and abs(k) <= q and abs(i)+abs(k) <= q*1.55
    for i in range(-r-1, r+2):
        for k in range(-r-1, r+2):
            t = np.arctan2(k, i); hh = h-casse*h*max(0, np.sin(t*1.+graine))*(.6+.6*float(hsh(np.array(i//2+30), np.array(k//2+30), graine+100)))
            if dedans(i, k, r):
                p.box(a+i, y0+fond, b+k, a+i, y0+int(hh), b+k, PF)
                if dedans(i, k, r-1.01) if r < 4 else dedans(i, k, r-1.6): p.box(a+i, y0+1, b+k, a+i, y0+h+2, b+k, "air"); [p.set(a+i, y0+d_, b+k, PM if hb(.8) else "air") for d_ in dalles if d_ < h-2 and hb(.75)]; p.set(a+i, y0, b+k, DF)
            elif dedans(i, k, r+1) and hh > h*.8 and h > 10:   # la couronne en encorbellement
                hh > h-1.5 and (p.set(a+i, y0+h-1, b+k, esc(PF, "west" if i > r else "east" if i < -r else "north" if k > r else "south", True)), p.set(a+i, y0+h, b+k, PF), (i+k) % 2 == 0 and p.set(a+i, y0+h+1, b+k, PF))
    for y in range(4, h-3, 6):   # des meurtrieres et des fenetres en arc
        for i, k in ((0, -r), (0, r), (-r, 0), (r, 0)): p.get(a+i, y0+y, b+k) > 1 and (p.box(a+i, y0+y, b+k, a+i, y0+y+2, b+k, "air"), p.get(a+i, y0+y+3, b+k) > 1 and p.set(a+i, y0+y+3, b+k, esc(PF, "north" if i else "west", True)))
    if porte: dx, dz, f = COTE[porte]; [p.box(a+dx*q+(s if dz else 0), y0+1, b+dz*q+(s if dx else 0), a+dx*q+(s if dz else 0), y0+3+(s == 0), b+dz*q+(s if dx else 0), "air") for q in range(r-2, r+2) for s in (-1, 0, 1)]
    if toit_ == "or":
        q = r+2
        for t in range(q+1):
            for i in range(-q+t, q-t+1):
                for k in range(-q+t, q-t+1):
                    if max(abs(i), abs(k)) == q-t and hb(.80) and np.sin(np.arctan2(k, i)+graine) < .55: f = "west" if i == q-t else "east" if i == -q+t else "north" if k == q-t else "south"; p.set(a+i, y0+h+1+t, b+k, esc(TO, f))
        [p.box(a+s*(r-1), y0+h-2, b+u*(r-1), a+s*(r-1), y0+h+1, b+u*(r-1), po()) for s in (-1, 1) for u in (-1, 1)]
    if toit_ == "touffe": x, z = p.at(a, b); planter("buisson", x, z, 3, y=p.y+y0+h-1)
def pan_or(p, a0, b0, a1, b1, y, sens, reste=.72, graine=5):
    """Un pan de toit dore qui s'effondre : des rangs de tuiles, troues, sur leurs chevrons."""
    n = (b1-b0 if sens in "ns" else a1-a0)+1
    for t in range(n):
        for u in (range(a0, a1+1) if sens in "ns" else range(b0, b1+1)):
            a, b = (u, b0+t if sens == "s" else b1-t) if sens in "ns" else (a0+t if sens == "e" else a1-t, u); g = float(hsh(np.array(u//2+70), np.array(t//2+70), graine)); f = {"n": "north", "s": "south", "e": "east", "w": "west"}[sens]
            if g < reste: p.set(a, y+t, b, esc(TO, f))
            elif g < reste+.12: p.set(a, y+t, b, ob("contrefiche_sombre", OPP[f]))
def chateau(p, nom="chateau en ruine"):
    """Le vieux chateau : le pont et sa herse brisee, la cour a l'arbre rouge, la salle du trone sous son toit creve, la rosace, les tours, les terrasses."""
    x0, z0 = p.at(0, 0); r_ = p.rect(-50, 0, 50, 102); USED[r_] = True; T[r_] = np.where(rnd[r_] < .40, pid("o:pave_feuilles"), np.where(rnd[r_] < .60, pid("o:herbe_feuilles"), np.where(rnd[r_] < .8, pid("o:litiere_orange"), pid(DF)))); HJ = lambda u, g: float(hsh(np.array(u+50), np.array(g), 93))
    # --- le pont : deux arches de pierre, les parapets rompus, la travee de droite tombee dans le ravin
    USED[p.rect(-7, -30, 7, 0)] = True
    for b in range(-30, 1):
        for a in range(-5, 6):
            x, z = p.at(a, b); g = I(x, z); s = int(H[g])-p.y
            if b < -23: p.box(a, min(s, -1), b, a, 0, b, DF if abs(a) < 4 else PF); p.box(a, 1, b, a, 5, b, "air"); continue
            c = -8 if b >= -15 else -20 if 0 else -22; k = (b+7.5)/7. if b >= -15 else (b+20)/4.6; vo = -2-int(round(9*(1-np.sqrt(max(0, 1-k*k)))))
            p.box(a, vo if abs(k) < 1 else s, b, a, 0, b, PF); p.set(a, 0, b, DF if abs(a) < 4 else PF); p.box(a, 1, b, a, 6, b, "air")
            if abs(a) == 5 or abs(a) == 4: hh = [2, 1, 2, 0, 1, 2, 1][(b*3+a) % 7] if hb(.85) else 0; abs(a) == 4 and hh and (p.set(a, 1, b, PF), hh > 1 and p.set(a, 2, b, dal(PF) if hb(.5) else PF)); abs(a) == 5 and p.set(a, 0, b, dal(PF, True) if hb(.6) else "air")
    for b in (-28, -22, -16, -10, -4):
        for s in (-1, 1):
            if (b, s) == (-10, -1) or (b, s) == (-4, -1): continue
            p.box(s*4, 1, b, s*4+s*0, 2, b, PF); p.box(s*5, 0, b, s*5, 2, b, PF); p.box(s*4, 2, b, s*5, 2, b, PF); p.set(s*4, 3, b, LAN)
    for b in range(-12, -1):
        for a in range(-6, 0):
            if a < -1-int(1.5*abs(np.sin(b*.9)))+0 and not (a > -2): p.box(a, -4, b, a, 6, b, "air")
    [p.set(a, 0, b, dal(DF)) for a in (-1, -2) for b in range(-12, -1) if p.get(a, 0, b) <= 1 and hb(.4)]
    for k in range(5):   # le tablier de bois casse, pendu a ses chaines
        for a in (-5, -4, -3): hb(.9) and p.set(a, -2-k, -4-k if 0 else -7+k, ob("planche_penchee", "south"))
    for a in (-5, -3): [p.set(a, y, -2, "o:grosse_chaine[facing=north]") for y in range(-5, 8)]; p.set(a, -6, -2, ob("chaine_anneau"))
    # --- le chatelet : l'arche, la herse a demi levee, deux grosses tours inegales, les bannieres en loques
    p.box(-7, -8, 0, 7, 15, 9, PF); arche(p, 0, 0, 9, 4, 6, ep=2.); p.box(-4, 0, 0, 4, 0, 9, DF); [p.box(a, 14+int(4*HJ(a//2, 3)), b, a, 22, b, "air") for a in range(-7, 8) for b in range(0, 10)]; [p.box(a, 13, 3, a, 22, 7, "air") for a in range(-5, 6)]
    for a in range(-4, 5):
        fin = 6+int(3.4*HJ(a, 5)); [p.get(a, y, 2) == 1 and p.set(a, y, 2, "o:herse[facing=north]") for y in range(fin+1, 11)]; p.get(a, fin, 2) == 1 and p.set(a, fin, 2, "o:herse_pointes[facing=north]")
    [p.set(a, y, 3, "o:grosse_chaine[facing=north]") for a in (-3, 3) for y in (8, 9, 10)]; [p.set(s*5 if 0 else s*4, 4, 5, LAM+f"[facing={'west' if s > 0 else 'east'}]") for s in (-1, 1)]; [p.set(s*6, 4, -1, LAM+"[facing=north]") for s in (-1, 1)]
    tour_ruine(p, 13, 4, 6, 24, .30, None, 0, -12, 2, "s", (7, 14)); tour_ruine(p, -13, 4, 6, 19, .42, None, 0, -12, 4, "s", (7, 14)); loque(p, 12, 9, -3, "north", "loque_roue"); loque(p, -14, 7, -3, "north", "loque_roue"); [p.box(s*8, 1, 9 if 0 else 8, s*9, 3, 10, "air") for s in ()]
    p.box(-7, 12, 2, 7, 12, 8, PF); 
    # --- l'enceinte et ses tours
    f_ = lambda b0, k, m0=4: (lambda u: m0+k*(.5+.5*np.sin(u*.21+b0))+3*HJ(u//6, 7))
    mur_ruine(p, "a", 0, 2, 20, 38, f_(1, 6, 5), [(24, 1.5, 4, 2, True), (29, 1.5, 4, 2, True), (34, 1.5, 4, 2, True)], dy=-10); mur_ruine(p, "a", 0, 2, -38, -20, f_(2, 6, 6), [(-24, 1.5, 4, 2, True), (-30, 2.5, 5, 0, True)], dy=-10)
    mur_ruine(p, "b", 47, 2, 10, 90, f_(3, 6), [(u, 1.5, 3, 2, u % 3 == 0) for u in range(16, 88, 8)], dy=-6); mur_ruine(p, "a", 98, 2, -36, 38, f_(4, 7), [(u, 1.5, 4, 2, u % 2 == 0) for u in range(-30, 36, 7)], dy=-6); mur_ruine(p, "b", -48, 2, 10, 60, f_(5, 5, 3), [(u, 2.5, 4, 1, True) for u in range(17, 58, 9)], dy=-8); mur_ruine(p, "b", -48, 1, 84, 90, f_(5, 3, 2), dy=-8)
    tour_ruine(p, 43, 5, 5, 30, .30, None, 0, -12, 1, "s"); tour_ruine(p, -43, 5, 5, 25, .16, "or", 0, -14, 3, "s"); tour_ruine(p, 43, 95, 5, 27, .4, "touffe", 0, -10, 5, "n")
    tour_pierre(p, -42, 94, -8 if 0 else 0, 27, 4, "n", nom+" tour", True); p.box(-46, -10, 90, -38, -1, 98, PF)
    # les remblais : la pierre descend dans la roche du bord
    for a in range(-50, 51, 1):
        for b, ok in ((-1, True), (-2, HJ(a//3, 9) > .5)): ok and p.get(a, -1, b) <= 1 and abs(a) > 5 and p.box(a, -9-int(5*HJ(a//2, 11)), b, a, -1-int(3*HJ(a//2, 12)), b, tb_([PF, PF, RG]))
    # --- la cour a l'arbre : des arcades sans toit, les hautes fenetres de bois, le grand arbre rouge
    p.box(-19, 0, 11, 19, 0, 54, DF)
    for s in (-1, 1):
        mur_ruine(p, "b", s*20-(s < 0), 2, 11, 55, lambda u, s=s: 15+4*np.sin(u*.17+s)+4*HJ(u//8, 20+s), [(16+k*8, 2.5, 8, 0, k % 2 == (s > 0)) for k in range(5)], bris=.3)
        for k in range(6): h = int(13+5*HJ(k, 22+s)); pilier(p, s*18, 12+k*8 if k < 5 else 53, 1, h, 1); hb(.6) and loque(p, s*16, int(RB.integers(3, 7)), 12+k*8 if k < 5 else 53, "west" if s > 0 else "east", tb_(["fissure_a", "fissure_b"]))
        for k in range(5):   # des arcs qui n'ont plus rien a porter
            if hb(.72): b0 = 13+k*8; [[p.get(s*18, y, b0+u) <= 1 and p.set(s*18, y, b0+u, PF) for y in (10+int(3.2*np.sqrt(max(0, 1-((u-3)/3.6)**2))), 11+int(3.2*np.sqrt(max(0, 1-((u-3)/3.6)**2))))] for u in range(0, 7)]
    mur_ruine(p, "a", 55, 2, -21, 21, lambda u: 17+3*np.cos(u*.3)+4*HJ(u//4, 25), [(-15, 1.5, 3, 1, True), (-9, 1.5, 3, 1, True), (9, 1.5, 3, 1, True), (15, 1.5, 3, 1, True)]+[(u, 1.5, 4, 9, True) for u in (-15, -9, -3, 3, 9, 15)], bris=.2); arche(p, 0, 55, 56, 3, 4, ep=1.6); [p.set(a, 8, 54, dal(PF, True)) for a in range(-17, 18) if hb(.8)]
    mur_ruine(p, "a", 10, 1, -21, -8, lambda u: 6+3*HJ(u//3, 26), bris=.4); mur_ruine(p, "a", 10, 1, 8, 21, lambda u: 8+3*HJ(u//3, 27), bris=.4)
    loque(p, 17 if 0 else 16, 4, 27, "west", "loque_roue"); loque(p, -7, 4 if 0 else 9, 54, "north", "loque_roue") if 0 else loque(p, 5 if 0 else 4, 9, 54, "north", "loque_roue") if 0 else None
    x, z = p.at(-7, 34); g = Geant(x, p.y+1, z, 26, 44, 951); q = g.r
    g.tube([(0, -4, 0), (0, 5, 0), (1, 12, 1), (0, 18, 1)], [5.2, 4.0, 3.2, 2.6], .8)
    for k in range(9): t = k/9*6.28+q.uniform(-.2, .2); L = q.uniform(8, 13); g.tube([(np.cos(t)*2.5, 4.5, np.sin(t)*2.5), (np.cos(t)*5.4, 2.2, np.sin(t)*5.4), (np.cos(t+.25)*L*.8, .3, np.sin(t+.25)*L*.8), (np.cos(t+.1)*L, -1.6, np.sin(t+.1)*L)], [2.2, 1.7, 1.2, .7])
    for k in range(8): t = k/8*6.28+q.uniform(-.25, .25); L = q.uniform(10, 16); y = 11+q.uniform(0, 6); e = (np.cos(t+.3)*L, y+q.uniform(3.5, 8), np.sin(t+.3)*L); g.tube([(0, y, 0), (np.cos(t)*L*.45, y+3.4, np.sin(t)*L*.45), e], [2.1, 1.5, .8]); g.nuage(e[0], e[1]+1, e[2], q.uniform(5, 7), 3.2, [0, 0, 1, 0, 0, 2, 0, 0][k])
    g.tube([(0, 17, 0), (-1, 23, 1), (1, 27, 0)], [2.4, 1.6, .9]); g.nuage(0, 27, 0, 8.6, 4.4, 0); g.nuage(2, 31, -1, 5.2, 3.2, 0); g.pose()
    for _ in range(46):   # des blocs tombes, entre les racines
        t, s = q.random()*6.28, q.uniform(6, 14); a, b = int(-7+np.cos(t)*s), int(34+np.sin(t)*s); p.get(a, 1, b) <= 1 and abs(a) < 17 and not (abs(a) < 3 and (b < 24 or b > 46)) and p.set(a, 1, b, tb_([PF, PFM, dal(PF), ob("pierre_tombee_1"), ob("pierre_tombee_3"), "o:touffe_or", "o:touffe_olive"]))
    # --- la salle du trone : elle regarde le sud, haute de quatre marches
    S_ = p.sub(-14, 4, 73, 3); W, L = 16, 48; S_.box(-W-1, -4, 0, W+1, 0, L+2, PF); S_.box(-W+1, 0, 1, W-1, 0, L, DF); S_.box(-W, 1, 1, W, 40, L+2, "air")
    pig = lambda u: 34-max(0, abs(u)-7)*1.7   # le pignon : il monte en gradins vers la rosace
    mur_ruine(S_, "a", 0, 2, -W-1, W+1, pig, [(-11, 1.6, 7, 2, True), (11, 1.6, 7, 2, True)], bris=.10); arche(S_, 0, 0, 1, 3.4, 5, ep=2.); cy = 24
    for a in range(-6, 7):
        for y in range(cy-6, cy+7):
            d = np.hypot(a, y-cy); [S_.set(a, y, b, "air" if d <= 4.75 else PF) for b in (0, 1) if d <= 6.3 and (d <= 4.75 or not (a < -1 and y > cy+2 and hb(.55)))]
    for i, j in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rosace.json"))): S_.set(4-i, cy+4-j, 1, f"o:rosace_{i}{j}[facing=north]")
    for s in (-1, 1): [S_.box(s*(W+1-3*k if 0 else 16-6*k), -4, -1-w, s*(17-6*k if 0 else 16-6*k)+0, (18, 26)[k]-w*7, -1-w, PF) for k in (0, 1) for w in (0, 1, 2)]
    mur_ruine(S_, "b", W, 2, 2, L+1, lambda u: 15+3*np.sin(u*.2)+3*HJ(u//5, 31), [(8, 2.5, 7, 2, True), (22, 2.5, 7, 2, True), (30, 2.5, 7, 2, True), (38, 2.5, 7, 2, True)], bris=.2); arche(S_, 14, W, W+1, 3, 4, "b", ep=1.6); mur_ruine(S_, "b", -W-1, 2, 2, L+1, lambda u: 19-2*HJ(u//4, 32), [(u, 1.5, 6, 6, True) for u in (8, 24, 40)], bris=.08); mur_ruine(S_, "a", L+1, 2, -W-1, W+1, lambda u: 23-abs(u)*.2, bris=.05)
    for s in (-1, 1):
        for b in (6, 14, 22, 30, 38):
            if s > 0 and b == 14: continue
            h = 15 if HJ(b, 33+s) > .25 else 8; pilier(S_, s*11, b, 1, h, 1, h > 9); hb(.75) and loque(S_, s*11-s*2 if 0 else s*9, int(RB.integers(3, 7)), b, "west" if s > 0 else "east", tb_(["fissure_a", "fissure_b"]))
            if h > 9: S_.set(s*11, 16, b, PF); S_.box(*sorted((s*11, s*15))[:1], 16, b, sorted((s*11, s*15))[1], 16, b, po("x")); [S_.set(s*(9-k), 15+k if 0 else 16+k, b, ob("contrefiche_sombre", "east" if s > 0 else "west")) for k in (1, 2)]
    for b, k in ((6, .45), (14, .7), (22, .35), (30, .8), (38, 1.), (45, 1.)):   # la charpente crevee ; le fond de la salle garde son toit
        for a in range(-15, 16): (abs(a) > 14*(1-k) or b > 34) and (b < 36 or abs(a) > 8) and hb(.93) and S_.set(a, 18, b, po("x"))
        for s in (-1, 1): [S_.set(s*(15-u), 19+u, b, ob("contrefiche_sombre", "west" if s < 0 else "east")) for u in range(0, 12) if hb(k)]
    for b in range(1, L+1):
        for a in range(-15, 16):
            t = 15-abs(a); g = float(hsh(np.array(a//3+60), np.array(b//3+60), 95)); f = "east" if a < 0 else "west"
            if g < (.95 if b > 36 else .10+.35*(b > 28)) and t < 14: S_.set(a, 19+t, b, esc(TO, f)); S_.set(a, 18+t, b, dal(PS, True))
    S_.box(-15, 19, L+1, 15, 19, L+1, PF); [S_.box(a, 19, L+1, a, 19+15-abs(a), L+2, PF) for a in range(-15, 16)]
    # l'estrade, le tapis dechire, le trone de pierre sous la grande banniere
    for k in range(6):
        b = 33+k; l = 11-k//2
        for a in range(-l, l+1): S_.box(a, 1, b, a, k, b, PF) if k else None; S_.set(a, 1+k, b, ob("marche_tapis_"+("droite" if a == -3 else "gauche" if a == 3 else "trouee" if hb(.14) else "milieu"), "north") if abs(a) <= 3 else esc(PF, "south"))
        [S_.box(s*(l+1), 1, b, s*(l+1), 1+k-(k > 3), b, PF) for s in (-1, 1)]
    S_.box(-9, 1, 39, 9, 5, L, PF); S_.box(-9, 6, 39, 9, 6, L, DF); S_.box(-9, 7, 39, 9, 14, L, "air"); tap = lambda a, b, y, k=1.: hb(k) and S_.get(a, y, b) <= 1 and S_.set(a, y, b, f"o:tapis_fort_{'b' if abs(a) == 3 else 'c'}[facing={'east' if a == 3 else 'west' if a == -3 else 'north'}]")
    [tap(a, b, 7) for a in range(-3, 4) for b in range(39, 45)]; [tap(a, b, 1, .93-.013*(32-b)**1.25) for a in range(-3, 4) for b in range(9, 33)]
    S_.box(-3, 7, 45, 3, 7, 47, PF); [S_.set(a, 7, 44, esc(PF, "south")) for a in range(-2, 3)]; S_.box(-1, 8, 46, 1, 8, 47, PF); S_.box(-1, 9, 47, 1, 13, 47, PF); S_.set(0, 14, 47, PF); [S_.set(s, 14, 47, dal(PF)) for s in (-1, 1)]; [S_.box(s*2, 8, 45, s*2, 9, 47, PF) for s in (-1, 1)]; [S_.set(s*2, 10, 47, PF) for s in (-1, 1)]; [S_.set(s*2, 10, 45, dal(PF)) for s in (-1, 1)]; S_.set(0, 9, 46, dal("o:toile_rubis")); S_.set(0, 12, 46, ob("roue_pierre")); S_.set(0, 8, 45, "air"); [S_.set(a, 8, 45, "air") for a in (-1, 1)]
    S_.box(-5, 7, L, 5, 18, L, PF); loque(S_, -3, 9, L-1, "north", "loque_royale") if 0 else (S_.box(-6, 9, L, 6, 25, L, PF), loque(S_, -5, 9, L-1, "north", "loque_royale"))
    for a, b, n, f in ((-7, 16, "toile_vieille", "north"), (7, 18, "toile_vieille_b", "north")): loque(S_, a if a > 0 else a-1, b, L-1, f, n)
    [loque(S_, s*15, 12, 36 if s > 0 else 34, "west" if s > 0 else "east", "toile_vieille_b") for s in (-1, 1)]
    for a, b in ((-7, 30), (7, 30), (-7, 18), (7, 18), (-10, 42) if 0 else (-8, 40), (8, 40)): y = 7 if b > 38 else 1; S_.set(a, y, b, ob("socle_fort")); S_.set(a, y+1, b, ob("socle_fort_haut")); S_.set(a, y+2, b, ob("vasque_fort"))
    for a, b in ((-14, 10), (14, 26), (-14, 34), (13, 34), (-13, 22), (13, 6)): S_.set(a, 1, b, PF); S_.set(a, 2, b, LAN)
    for _ in range(60):
        a, b = int(RB.integers(-15, 16)), int(RB.integers(3, 33)); abs(a) > 5 and S_.get(a, 1, b) <= 1 and S_.set(a, 1, b, tb_([PF, dal(PF), ob("pierre_tombee_1"), ob("pierre_tombee_2", "east"), ob("pierre_tombee_3"), ob("gravats_3"), ob("gravats_2"), PFM, ob("planche_cassee")]))
    for k in range(4): [S_.set(a, -k if 0 else 0-k, -1-k-0, esc(PF, "south")) for a in range(-5-k, 6+k)]; [S_.box(a, -4, -1-k, a, -k-1, -1-k, PF) for a in range(-5-k, 6+k)]
    for k in range(4): [p.set(a, 1+k, 57-0+k-0, esc(PF, "south")) if 0 else None for a in range(-3, 4)]
    for a in range(-3, 4):   # de la cour a la salle : quatre marches dans le passage
        for k in range(4): p.box(a, 1, 53+k, a, k, 53+k, PF) if k else None; p.set(a, 1+k, 53+k, esc(PF, "south")); p.box(a, 2+k, 53+k, a, 8+(k > 1), 53+k, "air") if abs(a) < 3 or k < 9 else None
        p.box(a, 1, 57, a, 4, 57, PF)
    arche(p, 0, 55, 58, 3, 4, y0=3, ep=1.5)
    for a in range(-3, 4): [p.set(a, 1+k, 53+k, esc(PF, "south")) for k in range(4)]; [p.set(a, k, 53+k, PF) for k in range(1, 4)]; p.box(a, 1, 57, a, 4, 58, PF); p.set(a, 4, 57, DF); p.set(a, 4, 58, DF)
    ARENES.append((nom, *(lambda q: (q[0], p.y+5, q[1]))(S_.at(0, 20)), 14)); piece(nom+" salle du trone", S_, 0, 1, 20, 2); piece(nom+" trone", S_, 0, 7, 41, 2); piece(nom+" cour", p, 8, 1, 34, 2); piece(nom+" pont", p, 1, 1, -8, 1)
    # --- les ailes : des salles sans toit, un puits, des jardins retournes a l'herbe
    def logis_ruine(q, w, l, h, g, sens="n", or_=None):
        """Une maison de pierre eventree : quatre murs inegaux, des baies, un reste de toit, ce qu'il y avait dedans."""
        q.box(-w, 0, 0, w, 0, l, DF); hf = lambda k: (lambda u: h*(.55+.6*HJ(u//4, g+k))); mur_ruine(q, "a", 0, 1, -w, w, hf(0), [(w-3, 1.2, 2, 2, True)]); mur_ruine(q, "a", l, 1, -w, w, hf(1), [(0, 1.5, 3, 2, True)]); mur_ruine(q, "b", -w, 1, 0, l, hf(2), [(l//2, 1.5, 3, 2, True)]); mur_ruine(q, "b", w, 1, 0, l, hf(3), [(l//2, 1.2, 2, 2, True)]); q.box(-1, 1, 0, 1, 3, 0, "air"); q.set(0, 4, 0, PF); [q.set(s, 4, 0, esc(PF, "west" if s < 0 else "east", True)) if 0 else q.set(s, 4, 0, PF) for s in (-1, 1)]
        for a, b, n in ((-w+1, 1, "tonneau_fort"), (-w+1, 2, "caisse_fort"), (w-1, l-1, "etagere_livres_fort"), (w-2, l-1, "coffre_tresor"), (-w+1, l-1, "commode"), (0, l//2, "table_fort"), (1, l//2, "tabouret_fort"), (w-1, 2, "planche_cassee"), (w-2, 1, "gravats_3")): q.get(a, 1, b) <= 1 and hb(.8) and q.set(a, 1, b, ob(n))
        q.set(-1 if 0 else w-1, 3, 1, LAM+"[facing=south]"); or_ and pan_or(q, *or_)
    logis_ruine(p.sub(33, 0, 18), 7, 12, 9, 40, or_=(-8, 6, 8, 13, 7, "n", .75, 41)); logis_ruine(p.sub(34, 0, 38), 8, 14, 11, 50, or_=(-9, -1, 2, 4, 9, "s", .55, 51)); logis_ruine(p.sub(-34, 0, 14), 8, 12, 8, 60, or_=(-9, -1, 9, 5, 7, "s", .8, 61)); logis_ruine(p.sub(-33, 0, 34), 7, 14, 10, 70, or_=(-8, 8, 8, 15, 8, "n", .5, 71))
    puits(p, -31, 90); [massif(p, a, b, a+5, b+3) for a, b in ((-38, 74), (-27, 79))]
    for a, b, g, c in ((41, 60, "moyen", 3), (42, 78, "moyen", 0), (12, 94, "moyen", 2), (-20, 94, "royal_petit", 0), (-28, 60, "moyen", 0), (-26, 90, "moyen", 3), (-40, 74, "royal_petit", 0), (-24, 7, "moyen", 3), (27, 34, "moyen", 0), (-42, 52, "moyen", 2)): x, z = p.at(a, b); planter(g, x, z, c, y=p.y)
    # les terrasses du sud : des murets, des degres, des restes d'arcades au bord du vide
    for a, b0, b1, h in ((-24, 58, 66, 1), (-24, 80, 92, 1), (-32, 56, 64, 2), (-32, 82, 96, 2)): mur_ruine(p, "b", a, 1, b0, b1, lambda u, h=h: h+1.6*HJ(u//2, 80), dy=0)
    for k, b in enumerate(range(62, 86, 8)): pilier(p, -45, b, 1, 7+k % 2*3, 1); k < 2 and [[p.set(-45, y, b+1+u, PF) for y in (8+int(2.6*np.sqrt(max(0, 1-((u-3)/3.6)**2))), 9+int(2.6*np.sqrt(max(0, 1-((u-3)/3.6)**2))))] for u in range(0, 7)]
    for a, b in ((-40, 66), (-36, 80), (-28, 73), (24, 60), (38, 90), (-20, 68)): borne_l(p, a, b)
    p.set(-30, 1, 86, ob("canon", "west")); p.set(-29, 1, 88, ob("boulets"))
    # la vie sur les ruines
    for a0, b0, a1, b1 in ((-50, -4, 0, 50), (1, -4, 50, 50), (-50, 51, 0, 102), (1, 51, 50, 102)): v = Vol(p, a0, 0, b0, a1, 46, b1); w = v.lire(); orner(v, (w <= 1) & (v.j > H[v.i, v.k]), .34, 1.1, .07, .035, haut=34)
    v = Vol(p, -7, 0, -30, 7, 6, 0); w = v.lire(); orner(v, (w <= 1) & (np.abs(v.a) < 5), .42, .6, 0, .03)
    for a, b, c in ((-16, 14, 0), (15, 22, 0), (16, 46, 3), (-15, 50, 0), (8, 14, 0), (-17, 24, 3), (13, 38, 0), (-3, 47, 0) if 0 else (-12, 13, 2), (-24, 62, 0), (-34, 66, 3), (-22, 84, 0), (-30, 96, 0), (24, 8, 0), (36, 34, 3), (-30, 30, 0), (-26, 8, 0)): x, z = p.at(a, b); planter("buisson", x, z, c, y=p.y)
    for a, b in ((-3, 12), (4, 17), (0, 24), (8, 10)): rais(S_, a, b, 30, 1)
# ------------------------------------------------------------------------------------------------ la mine d'or
def grande_grue(p, a, b, y, L=9, h=13, sens=-1, corde=5):
    """La grue des mineurs : un socle de pierre, un mat double ferre, une fleche etayee, un treuil, une caisse au bout de sa chaine. Elle suit a."""
    p.box(a-2, y-3, b-2, a+2, y, b+2, PF); p.box(a-3, y-4, b-3, a+3, y-2, b+3, PF); p.box(a-1, y+1, b-1, a+1, y+1, b+1, PM); [p.set(a+i, y+1, b+k, ob("poutre_ferree_miel")) for i in (-2, 2) for k in (-2, 2)]
    for k in (0, 1): p.box(a, y+1, b+k, a, y+h, b+k, po("y", "miel")); [p.set(a, y+t, b+k, ob("poutre_ferree_miel")) for t in (3, h-4, h)]
    for k in (0, 1): p.box(a+sens*L, y+h+1, b+k, a-sens*3, y+h+1, b+k, po("x", "miel")); p.set(a, y+h+2, b+k, dal(PM)); p.set(a+sens*L, y+h+1, b+k, ob("poutre_ferree_miel")); [p.set(a+sens*(1+t), y+h-4+t, b+k, ob("contrefiche_miel", "west" if sens > 0 else "east")) for t in range(5)]; [p.set(a-sens*(1+t), y+h-1+t, b+k, ob("contrefiche_miel", "east" if sens > 0 else "west")) for t in range(2)]
    p.set(a-sens*1, y+5, b, ob("tambour_treuil", "north")) if 0 else p.set(a, y+5, b-1, ob("tambour_treuil", "north")); [p.set(a-sens*3, y+h-t, b, "o:grosse_chaine[facing=north]") for t in range(0, h-6)]
    c = a+sens*(L-1); [p.set(c, y+h-t, b, "o:grosse_chaine[facing=north]") for t in range(corde)]; yy = y+h-corde; [p.set(c+i, yy, b+k, ob("contrefiche_sombre", "west" if i > 0 else "east") if k == 0 else ob("contrefiche_sombre", "north" if k > 0 else "south")) for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1))]; p.set(c, yy, b, "o:grosse_chaine[facing=north]"); p.box(c-1, yy-1, b-1, c+1, yy-1, b+1, ob("caisse_or")); p.box(c-1, yy-2, b-1, c+1, yy-2, b+1, PS)
def treteau(p, L, y, fond, larg=2, feux=2, pas=5, garde=True, rails=False, etoffe=.10):
    """Une passerelle de charpente le long d'une ligne brisee : le tablier, les garde-corps, les pieux et leurs croix jusqu'au sol. fond(a, b) : le sol, dessous."""
    L = np.array(L, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; pts = [(np.interp(t, d, L[:, 0]), np.interp(t, d, L[:, 1])) for t in np.arange(0, d[-1]+.01, .4)]; T_ = {}
    for u, w in pts:
        for i in range(-larg-1, larg+2):
            for k in range(-larg-1, larg+2):
                a, b = int(round(u))+i, int(round(w))+k; e = np.hypot(a-u, b-w); T_[(a, b)] = min(T_.get((a, b), 9), e)
    tab = {q for q, e in T_.items() if e <= larg+.35}; bord = {(a, b) for a, b in tab if any((a+i, b+k) not in tab for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    for a, b in tab:
        p.get(a, y, b) <= 1 and p.set(a, y, b, PM if (a, b) not in bord else po("x" if (a+1, b) in bord or (a-1, b) in bord else "z", "miel")); p.get(a, y+1, b) > 1 and "voie_mine" not in PAL[p.get(a, y+1, b)] and p.box(a, y+1, b, a, y+4, b, "air")
    n = 0
    for a, b in sorted(bord):
        if garde and p.get(a, y+1, b) <= 1:
            v = [((a+i, b+k) in tab, f) for i, k, f in ((1, 0, "e"), (-1, 0, "w"), (0, 1, "s"), (0, -1, "n"))]; hors = [f for t, f in v if not t]; bouche = any(p.get(a+COTE[f][0], y, b+COTE[f][1]) > 1 and p.get(a+COTE[f][0], y+1, b+COTE[f][1]) <= 1 for f in hors)
            if not bouche:
                coin = len(hors) != 1 or (a+b) % 4 == 0; f = COTE[hors[0]][2] if hors else "north"; p.set(a, y+1, b, ob("garde_poteau_miel") if coin else ob("garde_corps_miel", f)); n += coin
                if coin and n % (feux*2) == 0: p.set(a, y+2, b, LAN)
                elif not coin and hb(etoffe): dx, dz, _ = COTE[hors[0]]; p.get(a+dx, y+1, b+dz) <= 1 and p.set(a+dx, y+1, b+dz, ob("drap_rambarde", f))
    for t in np.arange(1, d[-1], pas):
        u, w = np.interp(t, d, L[:, 0]), np.interp(t, d, L[:, 1]); u2, w2 = np.interp(min(d[-1], t+.5), d, L[:, 0]), np.interp(min(d[-1], t+.5), d, L[:, 1]); q = max(1e-6, np.hypot(u2-u, w2-w)); nx, nz = -(w2-w)/q, (u2-u)/q
        for s in (-1, 1):
            a, b = int(round(u+nx*larg*s)), int(round(w+nz*larg*s)); g = fond(a, b); g < y-1 and p.box(a, g, b, a, y-1, b, po("y", "miel")); y-g > 4 and [p.set(a, k, b, ob("poutre_ferree_miel")) for k in range(y-2, g+1, -7)]
            f = ("west" if nx*s > 0 else "east") if abs(nx) > abs(nz) else ("north" if nz*s > 0 else "south"); dx, dz = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}[f]
            y-g > 3 and [p.get(a+dx*k, y-3+k, b+dz*k) <= 1 and p.set(a+dx*k, y-3+k, b+dz*k, ob("contrefiche_miel", f)) for k in (1, 2)]
def mine_or(p, nom="mine d'or"):
    """La grande mine d'or : le portail et sa grue, la voie sur ses treteaux au-dessus du torrent, la galerie boisee, la fonderie aux trois feux, la caverne et son lac."""
    HL = lambda a, b: int(H[I(*p.at(a, b))])-p.y; r_ = p.rect(-26, -13, 24, 0); USED[r_] = True; T[r_] = np.where(rnd[r_] < .55, pid("o:pave_feuilles"), pid("o:pave_automne"))
    # --- le portail
    tertre(p, -27, 1, 27, 12, lambda a, b: 17-max(0, abs(a)-9)*.62+b*.4, 101)
    for b in range(0, 3): [p.box(a, 0, b, a, int(13-abs(a)*.35+2*float(hsh(np.array(a//2+9), np.array(b), 102))), b, tb_([PF, PF, RG, PFM])) for a in range(-11, 12)]
    arche(p, 0, -1, 2, 5.6, 4, ep=2.3); p.box(-5, 0, -1, 5, 0, 2, DF); [p.box(s*u, 0, -1-(u-8), s*u, (6, 4, 2)[u-8], -1, PF) for s in (-1, 1) for u in (8, 9, 10)]
    p.box(-4, 1, 0, -4, 7, 0, po("y", "miel")); p.box(4, 1, 0, 4, 7, 0, po("y", "miel")); p.box(-5, 8, 0, 5, 8, 0, po("x", "miel")); p.box(0, 8, 0, 0, 9, 0, po("y", "miel")); [p.set(s*4, 5, 0, ob("poutre_ferree_miel")) for s in (-1, 1)]; [p.set(s*(3-k), 6+k, 0, ob("contrefiche_miel", "east" if s < 0 else "west")) for s in (-1, 1) for k in (0, 1)]; p.set(0, 7, 0, LAP) if 0 else p.set(-2, 7, 0, LAP); p.set(2, 7, 0, LAP)
    for s in (-1, 1): p.box(s*9-1, 1, -1, s*9+1, 11, 0, PF); loque(p, s*9-1, 5, -2, "north", "loque_roue"); p.set(s*7, 4, -2, LAM+"[facing=north]")
    # --- la voie : elle sort de la galerie, tourne, file sur ses treteaux jusqu'a la cabane
    fond = lambda a, b: HL(a, b)+1
    treteau(p, [(16, -9), (34, -9), (48, -10)], 0, fond, 2, 2, 5); treteau(p, [(48, -13), (58, -13)], 0, fond, 6, 3, 5, etoffe=0)
    CLAIRIERE[p.rect(12, -18, 62, -3)] = True   # aucun arbre ne pousse dans les treteaux
    M = Maison(p, 50, -14, 58, -8, 0, (4,), sol=PM); M.toit("x"); M.porte("n", 54); M.fen("n", 51, 0, 2, 2); M.fen("w", -11, 0, 1, 2) if 0 else None; q = Piece(p, 51, -13, 57, -9, 0, 4, [("n", 54)]); q.suite("s", ["etagere_minerai", "caisse_or", "lit_fort_tete" if 0 else "commode", "tonneau_fort", "caisse_lingots"]); q.suite("e", ["bureau_fort", "caisse_fort"]); q.poutres(); [p.set(a, 1, b, ob(n)) for a, b, n in ((46, -13, "caisse_or"), (46, -14, "tonneau_fort"), (47, -7, "caisse_fort"), (59, -16, "tas_or"))]
    p.box(42, 0, -16, 49, 0, -13, PM); treteau(p, [(44, -13), (48, -13)], 0, fond, 3, 9, 4, garde=False)
    V1 = droite((0, 21), (0, -9), (46, -9)); [p.set(a, 0, b, PM) for a, b in V1 if p.get(a, 0, b) <= 1]; [p.box(a, 1, b, a, 4, b, "air") for a, b in V1 if b < 0 or b > 2]; voie(p, V1, 1); p.set(7, 1, -9, ob("wagonnet_or", "east")); p.set(30, 1, -9, ob("wagonnet_or", "east"))
    for b in range(-34, -12):   # l'allee de dalles et de feuilles jusqu'au portail
        for a in range(-13, 13): x, z = p.at(a, b); q = I(x, z); g_ = abs(a+1)+3*float(hsh(np.array(a//2+30), np.array(b//2+30), 104))+max(0, -13-b)*.18; g_ < 9 and WL[q] == 0 and abs(int(H[q])-p.y) < 4 and T.__setitem__(q, pid(tb_(["o:pave_feuilles", "o:pave_feuilles", "o:pave_feuilles", "o:pave_automne"]))); g_ < 8 and WL[q] == 0 and USED.__setitem__(q, True)
    # --- la grue du portail, les tas, les reserves
    grande_grue(p, -19, -5, 3, 9, 12, 1, 6); [p.set(a, 1, b, ob(n)) for a, b, n in ((-23, -9, "tas_or"), (-22, -10, "caisse_or"), (-24, -10, "caisse_fort"), (-14, -10, "tas_or"), (-13, -9, "tas_or_petit"), (11, -4, "tas_or"), (12, -3, "caisse_or"), (13, -4, "tonneau_fort"), (12, -5, "tas_or_petit"), (-7, -11, "tas_or_petit"))]; p.set(-24, 2, -10, ob("tonneau_fort"))
    for a in (-9, -4, 4): lampadaire(p, a, -12) if a != 4 else borne_l(p, a, -12)
    for a, b, c in ((-25, -3, 0), (-26, -7, 3), (15, -3, 0), (18, -2, 3), (21, -4, 0), (-12, -12, 3), (22, -12, 0), (10, -13, 0)): x, z = p.at(a, b); planter("buisson", x, z, c)
    # --- la galerie boisee
    v = Vol(p, -11, -1, 2, 11, 13, 30); n = v.bruit(5., 2431); air = (np.abs(v.a)+n*1.1 <= 7.6) & (v.y >= 1) & (v.y <= 10.4+n) & (v.b >= 3) & (v.b <= 26); creuser(v, air, [RG, RG, RS, RM], 2); v.mettre((v.y == 0) & (np.abs(v.a) <= 8) & (v.b >= 3) & (v.b <= 27) & (v.lire() != pid(PM)), DF)
    for b in (4, 10, 16, 22): cadre(p, -6, 6, b, 1, 8); p.set(-5, 5, b-1, LAM+"[facing=north]"); p.set(5, 5, b-1, LAM+"[facing=north]"); hb(.6) and [p.set(a, 10, b, po("y", "miel")) for a in (-6, 6)]
    V2 = [(1, 10), (2, 10), (3, 10), (3, 11), (3, 12), (3, 13), (3, 14), (4, 14), (5, 14)]+[(a, 14) for a in range(6, 26)]
    # l'etagere aux caisses et son echelle, a droite
    p.box(-7, 5, 11, -5, 5, 15, PM); [p.box(-5, 1, b, -5, 4, b, po("y", "miel")) for b in (11, 15)]; [p.set(a, 6, b, ob(n)) for a, b, n in ((-7, 11, "caisse_or"), (-7, 12, "caisse_fort"), (-7, 14, "tas_or"), (-7, 15, "caisse_or"), (-6, 15, "tonneau_fort"))]; p.box(-7, 1, 13, -7, 5, 13, RG); [p.set(-6, y, 13, "ladder[facing=east]") for y in range(1, 6)]; p.box(-7, 6, 13, -7, 7, 13, "air")
    for a, b, n in ((-6, 8, "caisse_fort"), (-7, 8, "caisse_or"), (-6, 18, "tonneau_fort"), (-7, 19, "caisse_fort"), (6, 7, "caisse_or"), (7, 6, "tonneau_fort"), (6, 19, "tas_or"), (-6, 20, "tas_or_petit"), (6, 20, "caisse_fort")): p.get(a, 1, b) <= 1 and p.set(a, 1, b, ob(n))
    def filons(v, part, g):
        """Des veines d'or dans les parois, en nuages."""
        w = v.lire(); a_ = w == 1; bord = nd.binary_dilation(a_) & np.isin(w, [pid(RG), pid(RS), pid(RM)]); k = v.bruit(3.4, g)+.5*v.bruit(1.7, g+1); s = np.quantile(k[bord], 1-part) if bord.any() else 9; m = bord & (k > s); v.melange(m, PG, [.38, .24, .24, .14]); return m
    voie(p, V1, 1)
    # --- la fonderie : trois feux, les etageres a minerai, la table des mineurs
    q = Vol(p, 6, -1, 6, 31, 11, 27); s_ = (q.a >= 10) & (q.a <= 28) & (q.b >= 8) & (q.b <= 24) & (q.y >= 1) & (q.y <= 8) | (q.a >= 6) & (q.a <= 10) & (np.abs(q.b-14) <= 2) & (q.y >= 1) & (q.y <= 5); creuser(q, s_, [PF, RG, PF, PFM], 1); q.mettre((q.y == 0) & (q.a >= 7) & (q.a <= 29) & (q.b >= 7) & (q.b <= 25), DF); p.box(7, 0, 12, 10, 0, 16, DF)
    for b in (12, 16): p.box(9, 1, b, 9, 5, b, po("y", "miel"))
    p.box(9, 6, 11, 9, 6, 17, po("z", "miel")); p.box(9, 5, 13, 9, 5, 15, "air")
    for a in (10, 16, 22, 28): p.box(a, 1, 8, a, 8, 8, po("y", "miel")); p.set(a, 6, 8, ob("poutre_ferree_miel")); p.box(a, 8, 8, a, 8, 24, po("z", "miel")); a in (16, 22) and p.set(a, 7, 14 if 0 else 16, LAP); p.set(a, 7, 9, ob("contrefiche_miel", "north"))
    for a in range(11, 28):
        if a in (16, 22): continue
        for y in (1, 3, 5): p.set(a, y, 8, ob("etagere_minerai" if hb(.8) else "caisse_or", "south"))
    for c in (13, 19, 25):   # un fourneau : la bouche en arc, le manteau en gradins, la cheminee
        p.box(c-2, 1, 21, c+2, 5, 24, PF); p.box(c-1, 2, 21, c+1, 3, 23, "air"); p.set(c, 4, 21, "air"); p.set(c, 4, 22, "air"); [p.set(c+s, 4, 21, esc(PF, "west" if s < 0 else "east", True)) for s in (-1, 1)]; [p.set(c+i, 2, 22, ob("fonderie_feu", "north")) for i in (-1, 0, 1)]; p.box(c-1, 1, 21, c+1, 1, 23, PF); p.box(c-3, 5, 20, c+3, 5, 20, dal(PF)); p.box(c-2, 6, 22, c+2, 6, 24, PF); [p.set(c+i, 6, 21, esc(PF, "south")) for i in range(-2, 3)]; p.box(c-1, 7, 23, c+1, 11, 24, PF); [p.set(c+i, 7, 22, esc(PF, "south")) for i in (-1, 0, 1)]; p.set(c, 5, 20, dal(PM)); p.box(c-1, 1, 20, c+1, 1, 20, dal(PF))
        x, z = p.at(c, 24); y1 = int(H[I(x, z)])-p.y; y1 > 11 and p.box(c, 12, 24, c, y1, 24, PF); p.box(c-1, y1, 23, c+1, y1+3, 25, PF); p.set(c, y1+4, 24, "campfire[facing=north,lit=true]") if 0 else p.set(c, y1+4, 24, dal(PF))
    voie(p, V2, 1); p.set(12, 1, 14, ob("wagonnet_or", "east")); [p.set(a, 1, 17, ob("table_carree")) for a in (17, 18, 19, 20)]; [p.set(a, 2, 17, n) for a, n in ((17, ob("marteau_mineur")), (18, ob("caisse_lingots") if 0 else ob("lingots")), (19, LAN), (20, ob("tas_or_petit")))]; [p.set(a, 1, 18, ob("tabouret_fort")) for a in (17, 19)]; p.set(18, 1, 16, ob("drap_rambarde", "north"))
    for a, b, n in ((22, 17, "tonneau_argent"), (24, 17, "caisse_lingots"), (26, 17, "caisse_lingots"), (27, 18, "caisse_or"), (11, 19, "tonneau_argent"), (28, 11, "coffre_tresor"), (28, 12, "coffre_tresor"), (28, 10, "caisse_or"), (27, 10, "tas_or"), (11, 10, "caisse_or"), (12, 10, "tas_or"), (22, 11, "caisse_lingots"), (23, 11, "caisse_or"), (17, 11, "tonneau_fort"), (28, 20, "caisse_fort"), (28, 21, "tonneau_fort")): p.get(a, 1, b) <= 1 and p.set(a, 1, b, ob(n))
    p.set(28, 2, 10, ob("tonneau_fort")); loque(p, 28, 2, 13, "west", "loque_roue"); p.set(10, 5, 19, ob("guirlande_corde", "east")); [p.set(a, 4, 9 if 0 else 9, LAM+"[facing=south]") for a in (16, 22)]; piece(nom+" fonderie", p, 21, 1, 14, 2); piece(nom+" galerie", p, -2, 1, 12, 2); piece(nom+" portail", p, 3, 1, -5, 2); piece(nom+" cabane", p, 54, 1, -11, 1)
    # --- la caverne
    BAS = -13; ca, cb, ra, rb = -27, 42, 35, 23; v = Vol(p, -70, -22, 14, 12, 30, 72); qa, qb = np.floor(v.a/3)*3+1, np.floor(v.b/3)*3+1; n3 = v.bruit(1e9, 1)*0; k3 = noise(qa/9., qb/9.+np.floor(v.y/4)*1.7, 2433); d = ((qa-ca)/ra)**2+((qb-cb)/rb)**2+.26*k3; haut = 5+19*np.sqrt(np.maximum(0, 1-np.clip(d, 0, 1)))+3*noise(qa/7., qb/7., 2434); HS = H[v.i, v.k]-p.y; haut = np.minimum(haut, HS-5)
    plate = (v.b <= 28) & (v.a >= -8) & (v.a <= 8); lac = np.hypot((v.a+51)/9.5, (v.b-43)/12.)+.12*k3; sol = np.where(plate, 0, np.where(lac < 1, BAS-1-np.round(6*np.sqrt(np.maximum(0, 1-lac))), BAS)); marche_ = np.where((d > .80) & ~plate & (lac > 1.25), np.round((d-.80)*34)*1., 0); sol = sol+np.where(sol == BAS, np.minimum(marche_, 9), 0)
    air = (d < 1) & (v.y > sol) & (v.y <= haut) & ~((v.a > -9) & (v.b < 27)) | plate & (v.b >= 22) & (v.y >= 1) & (v.y <= 11) & (np.abs(v.a) <= 7); creuser(v, air, [RG, RG, RS, RM], 2); v.mettre(air & (lac < 1) & (v.y <= BAS) & ~plate, "water"); fl = (v.y == sol) & (d < 1.02) & (lac >= 1) & ~plate; v.melange(fl & (v.y == BAS), ["o:pave_automne", DF, RG, "o:pave_feuilles"], [.55, .25, .10, .10]); v.mettre(plate & (v.y == 0) & (v.b >= 22), DF); or_ = filons(v, .13, 2440)
    q = Vol(p, -11, 1, 3, 11, 12, 27); filons(q, .10, 2450)
    def sol_(a, b):
        y = -1
        while y > -20 and p.get(a, y, b) <= 1: y -= 1
        return y+1
    # la passerelle fait le tour a mi-hauteur
    treteau(p, [(-2, 27), (-3, 40), (-8, 52), (-24, 58), (-42, 55), (-54, 47)], 0, sol_, 2, 2, 6, etoffe=.05)
    # une passerelle haute, contre la paroi du fond, et son echelle
    p.box(-29, 0, 60, -27, 8, 62, RG); [p.set(-28, y, 59, "ladder[facing=north]") for y in range(1, 9)]; treteau(p, [(-28, 61), (-36, 58), (-47, 52), (-53, 45)], 8, lambda a, b: 1 if p.get(a, 0, b) > 1 else sol_(a, b), 1, 2, 6, etoffe=.05); p.box(-28, 9, 59, -28, 11, 59, "air"); p.set(-28, 8, 59, "ladder[facing=north]"); p.set(-28, 9, 60, "air"); p.set(-28, 9, 59, "air")
    for a, b, f in ((-46, 62, "n"), (4, 40, "e") if 0 else (-10, 60, "n"), (-34, 19, "s")):   # des bouches de galerie abandonnees, dans les parois
        y0 = BAS; w0 = next((k for k in range(0, 16) if p.get(a, y0+3, b-COTE[f][1]*(k-8)*-1) > 1 and p.get(a, y0+3, b-COTE[f][1]*(k-7)*-1) > 1), None) if 0 else None
    # l'escalier de pierre descend de la galerie au sol
    for k in range(13):
        for b in (23, 24, 25): a = -9-k; p.box(a, BAS+1, b, a, -k-1 if k else 0, b, RG); p.set(a, -k, b, esc(PF, "east")); p.box(a, 1-k, b, a, 6-k, b, "air")
        p.box(-9-k, BAS+1, 26, -9-k, -k, 26, RG); p.set(-9-k, 1-k, 26, ob("garde_poteau_miel") if k % 3 == 0 else dal(PF)); k % 6 == 3 and p.set(-9-k, 2-k, 26, LAN); p.box(-9-k, BAS+1, 22, -9-k, 3-k, 22, RG)
    p.box(-9, 1, 23, -8, 4, 25, "air"); p.box(-8, 0, 22, 7, 0, 28, DF); p.box(-26, BAS+1, 22, -22, BAS+4, 26, "air"); [p.set(a, BAS, b, DF) for a in range(-26, -21) for b in range(22, 28)]
    # le pilier de la grue
    for a in range(-15, -5):
        for b in range(38, 47): d_ = max(abs(a+10.5), abs(b-42)); p.box(a, BAS, b, a, 0 if d_ < 4 else -1-int(8*float(hsh(np.array(a//2+40), np.array(b//2), 103))), b, tb_([RG, RG, RM, RS]))
    p.box(-14, 0, 39, -7, 0, 45, PM); p.box(-7, 0, 40, -4, 0, 44, PM); [p.set(-5, 1, b, "air") for b in range(40, 45)]; [p.set(-6, 1, b, "air") for b in range(40, 45)]; grande_grue(p, -11, 42, 4 if 0 else 1, 9, 13, -1, 6); [p.set(-14, 1, b, ob("garde_corps_miel", "west") if b % 3 else ob("garde_poteau_miel")) for b in (39, 40, 44, 45)]; [p.set(a, 1, 45, ob("garde_corps_miel", "south") if a % 3 else ob("garde_poteau_miel")) for a in range(-14, -6)]; [p.set(a, 1, 39, ob("garde_corps_miel", "north") if a % 3 else ob("garde_poteau_miel")) for a in range(-14, -6)]; p.box(-13, -2, 38, -13, -2, 38, RG); loque(p, -12, -9, 37, "north", "loque_roue")
    # la double chute tombe dans le lac
    tomb = "water[level=8]"
    for b in (41, 42, 43, 44):
        a0 = next((a for a in range(-52, -70, -1) if p.get(a, 6, b) > 1), -60); [p.box(a, 6, b, a, 8, b, "air") for a in range(a0, a0-4, -1)]; [p.set(a, 5, b, PF if 0 else RG) for a in range(a0+1, a0-5, -1)]; [p.set(a, 6, b, "water") for a in range(a0, a0-4, -1)]; p.set(a0-4, 6, b, RG); p.set(a0-4, 7, b, RG); p.box(a0-3, 9, b, a0, 9, b, RG)
        a1 = a0+1; y = 6
        while y > BAS and p.get(a1, y, b) <= 1: p.set(a1, y, b, tomb); y -= 1
    # le quai du lac, ses feux, les reserves d'or
    treteau(p, [(-39, 34), (-46, 36), (-47, 42)], BAS+1, lambda a, b: BAS-5, 2, 2, 4, etoffe=.1); [p.set(a, BAS+1, b, dal(PM)) for a, b in ((-36, 33), (-36, 34), (-36, 35))]
    for a, b, n in ((-20, 58, "tas_or"), (-22, 59, "caisse_or"), (-34, 60, "tas_or"), (-33, 58, "caisse_or"), (-14, 32, "tas_or"), (-16, 31, "caisse_or"), (-17, 31, "tonneau_fort"), (-38, 27, "tas_or"), (-37, 26, "caisse_lingots"), (-40, 57, "tas_or"), (-28, 25, "caisse_fort"), (-29, 25, "tonneau_fort"), (-30, 60, "tas_or_petit"), (-12, 50, "tas_or"), (-13, 52, "caisse_fort"), (-41, 29, "tas_or_petit")):
        y = next((y for y in range(BAS+8, BAS-1, -1) if p.get(a, y, b) > 1), None)
        if y is not None and p.get(a, y+1, b) <= 1 and p.get(a, y, b) != pid("water"): p.set(a, y+1, b, ob(n))
    for t in np.arange(.2, 6.28, .52):   # de petits feux autour de l'arene
        a, b = int(ca+np.cos(t)*21), int(cb+np.sin(t)*15.5); y = next((y for y in range(BAS+9, BAS-1, -1) if p.get(a, y, b) > 1), None)
        if y is not None and p.get(a, y+1, b) <= 1 and p.get(a, y, b) not in (pid("water"),) and PAL[p.get(a, y, b)] in (RG, RS, RM, DF, "o:pave_automne", "o:terre_automne", "o:pave_feuilles"): p.set(a, y+1, b, PF); p.set(a, y+2, b, LAN)
    # deux bouches de galerie, et la chambre au tresor au bout de la passerelle
    q = Vol(p, -74, 0, 40, -54, 9, 54); s_ = (np.hypot(q.a+65, q.b-47) <= 5.4) & (q.y >= 1) & (q.y <= 6) | (np.abs(q.b-47) <= 2) & (q.a >= -65) & (q.a <= -54) & (q.y >= 1) & (q.y <= 4); creuser(q, s_, [RG, RS, PF], 1); q.mettre((q.y == 0) & ((np.hypot(q.a+65, q.b-47) <= 6) | (np.abs(q.b-47) <= 2) & (q.a <= -54)), DF); cadre(p, -60 if 0 else -59, -59, 47, 1, 4) if 0 else None
    for b in (44, 50): p.box(-58, 1, b, -58, 4, b, po("y", "miel"))
    p.box(-58, 5, 44, -58, 5, 50, po("z", "miel")); p.box(-58, 1, 45, -58, 4, 49, "air"); filons(q, .22, 2460)
    for a, b, n in ((-69, 45, "coffre_tresor"), (-69, 47, "coffre_tresor"), (-69, 49, "coffre_tresor"), (-67, 43, "tas_or"), (-65, 43, "caisse_lingots"), (-63, 43, "caisse_or"), (-67, 51, "tas_or"), (-65, 51, "caisse_or"), (-63, 51, "tas_or"), (-68, 44, "tas_or"), (-68, 50, "tas_or")): p.get(a, 1, b) <= 1 and p.set(a, 1, b, ob(n, "east" if a == -69 else "north"))
    p.set(-65, 6, 47, LAP); p.set(-66, 1, 47, "@chest"); piece(nom+" tresor", p, -63, 1, 47, 2); piece(nom+" passerelle", p, -24, 1, 58, 2); piece(nom+" caverne", p, ca, BAS+1, cb, 3); piece(nom+" grue", p, -8, 1, 42, 1); x, z = p.at(ca, cb); ARENES.append((nom, x, p.y+BAS+1, z, 14))
    # le vide au-dessus du portail : du lierre, des grappes
    v = Vol(p, -28, 0, -13, 60, 24, 12); w = v.lire(); orner(v, (w <= 1) & (v.j > H[v.i, v.k]), .10, 1.2, .05, .02)
    salles_mine(p, BAS); etendards_mine(p, BAS, ca, cb)
# ------------------------------------------------------------------------------------------------ les salles de la mine
LEST = [RG, RG, RS, RM]; TM = "o:terre_mine"
def filons_(v, part, g):
    """Des veines d'or en nuages dans la roche qui borde le vide."""
    w = v.lire(); bord = nd.binary_dilation(w == 1) & np.isin(w, [pid(RG), pid(RS), pid(RM)]); k = v.bruit(3.4, g)+.5*v.bruit(1.7, g+1); s = np.quantile(k[bord], 1-part) if bord.any() else 9; v.melange(bord & (k > s), PG, [.38, .24, .24, .14])
def sol_mine(v, m, g, roc=.34):
    """Le sol battu, d'un seul tenant, et la roche nue qui affleure par plaques."""
    n = v.bruit(5.5, g+70); v.mettre(m & (n <= roc), TM); v.mettre(m & (n > roc), RG)
def cadre_(p, a, b, axe, y, h, larg=2, m="miel", feu=False, casse=False):
    """Un cadre de galerie en travers du passage ; axe : le sens de la galerie."""
    q = lambda u, yy, st: p.set(a+(u if axe == "b" else 0), yy, b+(u if axe == "a" else 0), st); f0, f1 = ("east", "west") if axe == "b" else ("south", "north"); t = "x" if axe == "b" else "z"
    for s in (-1, 1):
        for yy in range(y+1, y+h): q(s*larg, yy, po("y", m))
        q(s*larg, y+h-1, ob("poutre_ferree_"+m)); casse and s > 0 or q(s*(larg-1), y+h-1, ob("contrefiche_"+m, f0 if s < 0 else f1))
    for u in range(-larg, larg+1): casse and u == larg-1 or q(u, y+h, po(t, m))
    feu and q(0, y+h-1, LAP)
def boyau(p, P_, y, larg=2, h=5, g=1, part=.07, pas=6, sauf=(), sol=True, m="miel", feux=2, casse=0.):
    """Une galerie de mine : le vide aux bords irreguliers, le sol battu, les cadres de bois, les feux, les veines d'or. Rend ses cases."""
    L = droite(*P_); aa, bb = [a for a, b in L], [b for a, b in L]; e = larg+4; v = Vol(p, min(aa)-e, y-3, min(bb)-e, max(aa)+e, y+h+4, max(bb)+e); pl = np.ones(v.a.shape[::2], bool)
    for a, b in L: pl[a-min(aa)+e, b-min(bb)+e] = False
    d = nd.distance_transform_cdt(pl, "chessboard")[:, None, :]; n = v.bruit(4., g); w = v.lire(); bois = np.isin(w, [i for i, q in enumerate(PAL) if q.startswith(("o:poteau", "o:poutre", "o:contrefiche", "o:planches"))]); air = ((d+n*.8 <= larg+.45) | (d <= 1)) & (v.y >= y+1) & (v.y <= y+h-(d >= larg)+np.maximum(0, n)*1.4) & ~bois
    creuser(v, air, LEST, 2); filons_(v, part, g+40); s = (v.y == y) & (d <= larg+1) & ~bois & (w != pid("water")) & (w != pid(DF)); sol and sol_mine(v, s & nd.binary_dilation(air), g)
    k = 0
    for i, (a, b) in enumerate(L):
        if i % pas != pas//2 or i < 2 or i > len(L)-3: continue
        if len({L[i+j][0] for j in (-2, 0, 2)}) > 1 and len({L[i+j][1] for j in (-2, 0, 2)}) > 1 or any(abs(a-c) <= 3 and abs(b-f) <= 3 for c, f in sauf): continue
        k += 1; cadre_(p, a, b, "b" if L[i-1][0] == a else "a", y, h, larg, m, feux and k % feux == 0, hb(casse))
    return L
def garni(p, L, y, larg=2, pas=3, choix=None, sauf=()):
    """Les objets le long d'une galerie, contre les parois, jamais au milieu."""
    choix = choix or ["caisse_fort", "tonneau_fort", "caisse_charbon", "tas_charbon", "seau_minerai", "gravats_1", "gravats_3", "pioche_mur", "pelle_mur", "pioche_mur", "corde_lovee", "tas_or_petit", "pierre_tombee_2", "caisse_cassee", "tonneau_casse", "pioche_plantee"]
    for i in range(2, len(L)-2, pas):
        a, b = L[i]; s = -1 if hb() else 1; x = L[i-1][0] == a; aa, bb = (a+s*larg, b) if x else (a, b+s*larg)
        if hb(.25) or L[i-1][0] != L[i+1][0] and L[i-1][1] != L[i+1][1] or any(abs(a-c) <= 3 and abs(b-f) <= 3 for c, f in sauf): continue
        n = tb_(choix); f = ("east" if s < 0 else "west") if x else ("south" if s < 0 else "north"); u, w = (aa+s, bb) if x else (aa, bb+s)
        if p.get(aa, y+1, bb) > 1 or p.get(aa, y, bb) <= 1 or n.endswith(("mur", "plantee")) and p.get(u, y+2, w) <= 1: continue
        p.set(aa, y+(2 if n == "pioche_plantee" else 1), bb, ob(n, f if n.endswith(("mur", "plantee")) else tb_(NSEW)))
def alveole(p, a0, b0, a1, b1, y, h, g, brut=1., murs=None, sol=None, pr=None, voute=1.):
    """Une salle creusee : brute (les parois ondulent) ou taillee (brut=0)."""
    v = Vol(p, a0-4, y-3, b0-4, a1+4, y+h+4, b1+4); n = v.bruit(4.5, g); m = np.minimum(np.minimum(v.a-a0, a1-v.a), np.minimum(v.b-b0, b1-v.b))+.5; haut = h-np.maximum(0, 1.8-m)*voute+n*1.3*brut; air = (m+n*1.3*brut >= (.35 if brut else 0)) & (v.y >= y+1) & (v.y <= y+haut); creuser(v, air, murs or LEST, 2 if brut else 1)
    w = v.lire(); q = (v.y == y) & nd.binary_dilation(air, np.ones((3, 3, 3))) & ~np.isin(w, [pid(DF), pid("water")]); v.melange(q, sol, pr) if sol else sol_mine(v, q, g); return v
def four_(p, c, b, y, h):
    """Un grand fourneau maconne : la bouche en arc regarde +b, le manteau en gradins, la cheminee jusqu'a la voute."""
    p.box(c-2, y+1, b-3, c+2, y+5, b, PF); p.box(c-1, y+2, b-2, c+1, y+3, b, "air"); p.box(c, y+4, b-1, c, y+4, b, "air"); [p.set(c+s, y+4, b, esc(PF, "west" if s < 0 else "east", True)) for s in (-1, 1)]; [p.set(c+i, y+2, b-1, ob("fonderie_feu", "south")) for i in (-1, 0, 1)]
    p.box(c-3, y+5, b+1, c+3, y+5, b+1, dal(PF)); p.box(c-2, y+6, b-3, c+2, y+6, b-1, PF); [p.set(c+i, y+6, b, esc(PF, "north")) for i in range(-2, 3)]; p.box(c-1, y+7, b-3, c+1, y+h+1, b-2, PF); [p.set(c+i, y+7, b-1, esc(PF, "north")) for i in (-1, 0, 1)]; [p.box(c+s*2, y+1, b+1, c+s*2, y+2, b+1, po("y", "miel")) for s in ()]; [p.set(c+s*2, y+3, b+1, LAM+"[facing=south]") for s in (-1, 1)]
def salles_mine(p, B, nom="mine d'or"):
    """Sous la mine : les galeries, la reserve aux coffres, la salle des fours, les chantiers ou l'on mine, le dortoir et la chambre abandonnes, la salle effondree, la grande veine, la galerie noyee."""
    etat = RB.bit_generator.state; Y2 = -22; pose = lambda y, L: [p.get(a, y+1, b) <= 1 and p.get(a, y, b) > 1 and p.set(a, y+1, b, n if "[" in n else ob(n, f)) for a, b, n, f in L]; sur = lambda y, L: [p.set(a, y, b, n if "[" in n else ob(n, f)) for a, b, n, f in L]; N_, S_, E_, O_ = "north", "south", "east", "west"
    coffre = lambda f: f"@mine[facing={f}]"; rr_ = lambda a0, b0, a1, b1, y, L: [voie(p, [q for q in droite((a0, b0), (a1, b1)) if p.get(q[0], y+1, q[1]) <= 1 or "voie_mine" in PAL[p.get(q[0], y+1, q[1])]], y+1)] if L else None
    # --- le premier niveau : de la caverne a la caverne, en boucle ; une branche condamnee
    portes = ((17, 29), (17, 14), (10, 4), (-14, 4), (-37, 4), (-49, 10), (-49, 4), (5, 34), (17, 4))
    T1 = boyau(p, [(-5, 34), (17, 34), (17, 4), (-49, 4), (-49, 29), (-43, 31)], B, 2, 5, 2501, .08, 6, portes); BR = boyau(p, [(-49, 3), (-49, -8)], B, 2, 5, 2507, .05, 5, (), feux=0, casse=.7); PU = boyau(p, [(5, 24), (5, 33)], B, 1, 4, 2509, .05, 5, feux=0); boyau(p, [(17, 4), (19, 4)], B, 2, 5, 2511, .05, 9)
    # --- la reserve aux coffres
    a0, b0, a1, b1 = 21, 8, 33, 20; h = 6; alveole(p, a0, b0, a1, b1, B, h, 2521, 0, [PF, PF, PFM, RG], [DF], None, 1.); p.box(19, B+1, 13, 20, B+3, 15, "air"); p.box(19, B, 13, 20, B, 15, DF); [p.box(19, B+1, b, 20, B+4, b, PF) for b in (12, 16)]; p.box(19, B+4, 12, 20, B+4, 16, PF); [p.set(20, B+3, b, esc(PF, s, True)) for b, s in ((13, N_), (15, S_))]; p.set(18, B+3, 12, LAM+"[facing=west]"); p.set(18, B+3, 16, LAM+"[facing=west]"); p.box(18, B+1, 12, 18, B+2, 12, "air"); p.box(18, B+1, 16, 18, B+2, 16, "air")
    for a in (24, 30):
        for b in (11, 17): p.box(a, B+1, b, a, B+h, b, po("y", "miel")); p.set(a, B+4, b, ob("poutre_ferree_miel")); [p.set(a+i, B+5, b+k, ob("contrefiche_miel", f)) for i, k, f in ((1, 0, E_), (-1, 0, O_))]
        p.box(a, B+6, 8, a, B+6, 20, po("z", "miel"))
    for b in (11, 17): [p.set(a, B+6, b, po("x", "miel")) for a in range(21, 34)]
    p.set(27, B+6, 14, po("x", "miel")); p.box(25, B+6, 14, 29, B+6, 14, po("x", "miel")); p.set(27, B+5, 14, LAP)
    for a in range(21, 34):   # les etageres aux murs, et les coffres au pied
        for b, f in ((8, S_), (20, N_)):
            if a % 3 != 0 and a not in (21, 33): [p.set(a, B+y, b, ob(n, f)) for y, n in ((1, "etagere_minerai"), (2, "caisse_or" if 0 else "etagere_minerai"), (3, tb_(["caisse_fort", "tonneau_fort", "caisse_or", "caisse_lingots"])))]
            else: p.set(a, B+1, b, coffre(f)) if a not in (21, 33) else p.set(a, B+1, b, ob("tonneau_fort")); p.set(a, B+3, b, LAM+f"[facing={f}]") if a in (27,) else None
    sur(B+1, [(33, 10, "coffre_tresor", O_), (33, 12, coffre(O_), 0), (33, 13, "caisse_lingots", O_), (33, 14, "caisse_lingots", O_), (33, 15, "caisse_or", O_), (33, 16, coffre(O_), 0), (33, 18, "coffre_tresor", O_), (27, 13, "table_carree", N_), (28, 13, "table_carree", N_), (26, 13, "table_carree", N_), (26, 14, "table_carree", N_), (27, 14, "table_carree", N_), (28, 14, "table_carree", N_), (27, 16, "tabouret_fort", N_), (29, 12, "seau_minerai", N_), (22, 10, "caisse_fort", N_), (22, 18, "caisse_or", N_), (23, 18, "tonneau_argent", N_), (22, 11, "tonneau_fort", N_), (31, 18, "tas_or", N_), (31, 10, "tas_or", N_), (25, 10, "corde_lovee", N_), (25, 18, "tas_or_petit", N_)])
    sur(B+2, [(33, 13, "caisse_lingots", O_), (33, 14, "caisse_or", O_), (27, 14, "balance_or", N_), (28, 14, "lingots", N_), (26, 14, "livre_carte", N_), (26, 13, "tas_or_petit", N_), (28, 13, "bougies", N_), (22, 10, "tonneau_fort", N_), (22, 18, "caisse_fort", N_)]); loque(p, 33, B+3, 13, "west", "loque_petite"); loque(p, 33, B+3, 15, "west", "loque_petite"); piece(nom+" reserve", p, 23, B+1, 14, 1)
    # --- le dortoir abandonne
    v = alveole(p, 21, 24, 33, 33, B, 5, 2531, .55, None, [PM], None, 1.); p.box(18, B+1, 28, 21, B+3, 30, "air"); p.box(19, B, 28, 21, B, 30, PM); [p.box(20, B+1, b, 20, B+4, b, po("y", "miel")) for b in (27, 31)]; p.box(20, B+4, 27, 20, B+4, 31, po("z", "miel")); sur(B+1, [(20, 30, "planche_cassee", N_)]); p.set(20, B+3, 28, ob("planches_clouees", O_))
    n = v.bruit(3.2, 2533); v.mettre((v.y == B) & (v.lire() == pid(PM)) & (n > .30) & (v.a > 21), TM)
    for a in (24, 30): cadre_(p, a, 28, "a", B, 5, 4, "sombre", casse=a == 30)
    for a, n, f in ((22, "lit_casse", 0), (25, "paillasse", 0), (28, "lit_casse", 0), (32, "lit_fort", 0)): t, q = ("paillasse", "paillasse_pied") if n == "paillasse" else (n+"_tete", n+"_pied"); p.set(a, B+1, 24, ob(t, N_)); p.set(a, B+1, 25, ob(q, N_)); p.box(a, B+2, 24, a, B+3, 25, "air")
    for a, n in ((23, "paillasse"), (26, "lit_casse"), (29, "paillasse"), (32, "lit_casse")): t, q = ("paillasse", "paillasse_pied") if n == "paillasse" else (n+"_tete", n+"_pied"); p.set(a, B+1, 33, ob(t, S_)); p.set(a, B+1, 32, ob(q, S_)); p.box(a, B+2, 32, a, B+3, 33, "air")
    sur(B+1, [(23, 24, "caisse_cassee", S_), (26, 24, coffre(S_), 0), (29, 24, "tonneau_casse", N_), (27, 33, coffre(N_), 0), (30, 33, "caisse_fort", N_), (24, 33, "gravats_1", N_), (26, 29, "table_cassee", N_), (28, 28, "chaise_renversee", E_), (25, 30, "chaise_renversee", N_), (33, 29, "etabli_fort", O_), (33, 28, "gravats_3", N_), (29, 30, "ossements", E_), (31, 27, "planche_cassee", N_), (22, 32, "gravats_2", E_), (33, 26, "pioche_mur", O_), (23, 30, "pioche_sol", E_), (30, 30, "pierre_tombee_1", N_), (28, 26, "seau", N_), (25, 27, "tabouret_fort", N_), (31, 31, "caisse_cassee", O_), (29, 28, "pile_livres", N_), (24, 31, "pierre_tombee_2", N_)]); sur(B+2, [(33, 29, "bougies", O_), (30, 33, "journal_mineur", N_)]); loque(p, 27, B+2, 24, "south", "loque_petite"); p.get(24, B+4, 26) <= 1 and p.set(27, B+4, 28, ob("guirlande_corde", E_)); [p.get(a, B+4, b) <= 1 and p.set(a, B+4, b, "cobweb") for a, b in ((22, 25), (33, 32), (33, 25), (25, 32))]; piece(nom+" dortoir", p, 24, B+1, 29, 1)
    # --- la salle des fours
    h = 8; alveole(p, 1, -15, 19, 0, B, h, 2541, .35, [PF, RG, RG, PFM], [DF], None, 1.2); p.box(7, B+1, 1, 13, B+4, 2, "air"); p.box(7, B, 0, 13, B, 3, DF); arche(p, 10, 1, 1, 2.6, 2, y0=B, ep=1.4); p.box(8, B+1, 2, 12, B+4, 2, "air"); [p.set(a, B+4, 2, LAM+"[facing=south]") for a in (6, 14) if p.get(a, B+4, 2) <= 1]
    for c in (3, 8, 13, 18 if 0 else 17): four_(p, c, -12, B, h); [p.set(c, B+1, b, ob("rigole_or", E_)) for b in (-11, -10)]; p.set(c, B+1, -9, ob("creuset_or")); p.set(c-2, B+1, -11, ob("soufflet", N_)); p.set(c+2, B+1, -11, ob(tb_(["tas_charbon", "bac_charbon", "caisse_charbon"]), S_))
    for a in (5, 10, 15): p.box(a, B+1, -6, a, B+h, -6, po("y", "miel")) if a != 10 else None; p.box(a, B+h, -11, a, B+h, 0, po("z", "miel"))
    for a in (5, 15): p.set(a, B+5, -6, ob("poutre_ferree_miel")); [p.set(a, B+7, -6+k, ob("contrefiche_miel", f)) for k, f in ((1, S_), (-1, N_))]
    p.set(10, B+7, -6, "o:grosse_chaine[facing=north]"); p.set(10, B+6, -6, "o:grosse_chaine[facing=north]"); p.set(10, B+5, -6, ob("creuset_suspendu", N_)); p.set(10, B+7, -2, LAP)
    for a in (7, 8, 12, 13): p.set(a, B+1, -5, ob("moules_or", N_))
    p.box(9, B+1, -5, 11, B+1, -5, ob("table_moules", N_)); p.set(6, B+1, -5, ob("caisse_lingots", N_)); p.set(14, B+1, -5, ob("caisse_lingots", N_)); p.set(6, B+2, -5, ob("lingots", N_))
    for k, b in enumerate((-9, -8, -7)): p.set(1, B+1, b, f"furnace[facing=east,lit={'true' if k != 1 else 'false'}]"); p.set(19, B+1, b, f"blast_furnace[facing=west,lit={'true' if k != 1 else 'false'}]"); p.set(1, B+2, b, dal(PF)); p.set(19, B+2, b, dal(PF))
    sur(B+1, [(1, -5, coffre(E_), 0), (1, -4, "caisse_charbon", E_), (1, -3, "etagere_minerai", E_), (1, -2, "etagere_minerai", E_), (2, 0, "tonneau_fort", N_), (3, 0, "etabli_fort", N_), (4, 0, "ratelier_outils", N_), (5, 0, "caisse_or", N_), (19, -5, coffre(O_), 0), (19, -4, "caisse_or", O_), (19, -3, "bac_charbon", O_), (19, -2, "tas_charbon", O_), (18, -2, "tas_charbon", N_), (18, 0, "wagonnet_or", E_), (16, 0, "meule_grande", N_), (15, 0, "caisse_fort", N_)]); sur(B+2, [(1, -3, "etagere_minerai", E_), (1, -2, "caisse_lingots", E_), (3, 0, "marteau_mineur", N_), (5, 0, "tonneau_fort", N_), (19, -4, "caisse_lingots", O_)]); piece(nom+" fours", p, 10, B+1, -2, 1)
    # --- le chantier d'abattage : la paroi d'or, l'echafaudage, les wagonnets
    h = 9; v = alveole(p, -24, -15, -5, 0, B, h, 2551, 1.25, None, None, None, 1.6); filons_(v, .36, 2552); boyau(p, [(-14, 3), (-14, -2)], B, 2, 5, 2553, .1, 9, feux=0)
    for a in (-21, -16, -11, -6):
        for b in (-13, -10): p.box(a, B+1, b, a, B+4, b, po("y", "miel"))
    p.box(-22, B+4, -13, -5, B+4, -10, PM); [p.set(a, B+4, -9, po("x", "miel")) for a in range(-22, -4)]; [p.box(a, B+5, b, a, B+8, b, "air") for a in range(-21, -6) for b in range(-13, -9)]
    for a in range(-22, -4): a not in (-9, -8) and p.get(a, B+5, -9) <= 1 and p.set(a, B+5, -9, ob("garde_poteau_miel") if a % 4 == 0 else ob("garde_corps_miel", S_))
    p.box(-9, B+1, -9, -9, B+4, -9, po("y", "miel")); [p.set(-9, B+k, -8, "ladder[facing=south]") for k in range(1, 5)]; p.set(-9, B+4, -9, po("x", "miel")); p.box(-9, B+5, -9, -9, B+7, -8, "air"); [p.get(a, B+3, -9) <= 1 and p.set(a, B+3, -9, ob("contrefiche_miel", f)) for a, f in ((-20, E_), (-17, O_), (-15, E_), (-12, O_))]
    rr_(-14, 2, -14, -7, B, 1); p.set(-14, B+1, -6, ob("wagonnet_or", N_)); p.set(-14, B+1, -2, ob("wagonnet_vide", N_)); voie(p, [(a, -11) for a in range(-20, -9)], B+5); p.set(-18, B+5, -11, ob("wagonnet_pierre", E_)) ; p.box(-18, B+6, -11, -18, B+6, -11, "air")
    pose(B, [(-22, -6, "tas_or", N_), (-21, -7, "pierre_tombee_2", N_), (-20, -5, "gravats_3", N_), (-22, -2, "caisse_or", N_), (-21, -2, "seau_minerai", N_), (-17, -7, "tas_or", N_), (-16, -6, "gravats_1", E_), (-10, -6, "tas_or", N_), (-7, -5, "pierre_tombee_3", N_), (-7, -7, "gravats_2", N_), (-6, -2, "ratelier_outils", O_), (-7, -1, coffre(N_), 0), (-8, -1, "caisse_charbon", N_), (-19, -1, "tonneau_fort", N_), (-20, -1, "caisse_fort", N_), (-11, -3, "pioche_sol", N_), (-18, -3, "corde_lovee", N_), (-12, -7, "wagonnet_renverse", E_)]); pose(B+4, [(-20, -12, "seau_minerai", N_), (-15, -12, "tas_or_petit", N_), (-12, -12, "gravats_1", N_), (-7, -11, "caisse_or", N_)])
    for y, n in ((B+2, 7), (B+6, 6)):   # les pioches restees dans la paroi
        for a in RB.permutation(np.arange(-22, -5))[:n]:
            b = next((b for b in range(-8 if y < B+4 else -10, -20, -1) if p.get(a, y, b) > 1), None)
            if b is not None and p.get(a, y, b+1) <= 1 and PAL[p.get(a, y, b)].startswith("o:roc"): p.set(a, y, b+1, ob("pioche_plantee", S_))
    for a, b in ((-20, -4), (-9, -4)): p.get(a, B+1, b) <= 1 and p.set(a, B+1, b, PF); p.get(a, B+2, b) <= 1 and p.set(a, B+2, b, LAN)
    [p.set(a, B+6, -13, LAN) for a in (-16, -8) if p.get(a, B+6, -13) <= 1 and p.set(a, B+5, -13, PF) is None]; piece(nom+" chantier", p, -14, B+1, -4, 2); piece(nom+" echafaudage", p, -10, B+5, -11, 1)
    # --- la salle effondree : le plafond est tombe, un passage reste le long des bois
    h = 6; v = alveole(p, -44, -13, -30, 0, B, h, 2561, 1.1, None, None, None, 1.6); boyau(p, [(-37, 3), (-37, -2)], B, 1, 4, 2563, .05, 9, feux=0); n = v.bruit(2.6, 2565); tas = np.round(6.2-np.hypot((v.a+39)*.85, (v.b+9))*1.02+n*1.6); q = (v.lire() == 1) & (v.y > B) & (v.y <= B+tas); v.melange(q, LEST); w = v.lire(); cime = (w == 1) & (np.roll(w, 1, 1) > 1) & (v.y > B+1) & (v.y <= B+h-1); r = RB.random(w.shape); [v.melange(cime & (r >= u) & (r < u+.14), [f"o:{k}[facing={f}]" for f in NSEW]) for u, k in ((0, "gravats_3"), (.14, "pierre_tombee_2"), (.28, "gravats_1"))]
    for a, b, k in ((-36, -4, 1), (-32, -9, 0), (-42, -2, 0), (-33, -2, 1)): [p.set(a, B+y, b, po("y", "sombre")) for y in range(1, 3 if k else 6)]; p.set(a, B+3, b, ob("poutre_brisee", tb_(NSEW))) if k else p.set(a, B+5, b, ob("poutre_ferree_sombre"))
    pose(B, [(-43, -11, coffre(S_), 0), (-42, -11, "coffre_tresor" if 0 else "caisse_or", S_), (-33, -6, "ossements", E_), (-34, -5, "pioche_sol", N_), (-43, -4, "wagonnet_renverse", N_), (-31, -3, "poutre_brisee", O_), (-35, -1, "planche_cassee", N_), (-31, -11, "tonneau_casse", N_), (-32, -11, "caisse_cassee", N_), (-40, -1, "gravats_3", N_), (-41, -2, "pelle_mur", S_), (-43, -7, "ossements", N_), (-36, -2, "gravats_1", N_)]); [p.get(a, B+5, b) <= 1 and p.set(a, B+5, b, "cobweb") for a, b in ((-31, -1), (-43, -1), (-31, -12), (-34, -4))]
    p.set(-38, B+3, 1, ob("planches_clouees", S_)); p.set(-36, B+3, 1, ob("planches_clouees", S_)); p.set(-36, B+1, 1, ob("planches_clouees", S_)); p.get(-31, B+1, -5) <= 1 and (p.set(-31, B+1, -5, PF), p.set(-31, B+2, -5, LAN)); piece(nom+" effondree", p, -34, B+1, -3, 1)
    # --- la chambre du contremaitre, abandonnee
    v = alveole(p, -66, 6, -55, 16, B, 5, 2571, 0, [PF, PF, RG, PFM], [PM], None, .6); n = v.bruit(3., 2573); v.mettre((v.y == B) & (v.lire() == pid(PM)) & (n > .40), TM); p.box(-54, B+1, 9, -51, B+3, 11, "air"); p.box(-54, B, 9, -52, B, 11, PM); [p.box(-54, B+1, b, -53, B+4, b, po("y", "sombre")) for b in (8, 12)]; p.box(-54, B+4, 8, -53, B+4, 12, po("z", "sombre")); p.set(-53, B+3, 9, ob("planches_clouees", E_)); p.set(-53, B+1, 11, ob("planche_cassee", E_)) if 0 else None
    for a in (-64, -60, -56): p.box(a, B+5, 6, a, B+5, 16, po("z", "sombre")); [p.box(a, B+1, b, a, B+4, b, po("y", "sombre")) for b in (6, 16)]; [p.set(a, B+4, b, ob("contrefiche_sombre", f)) for b, f in ((7, S_), (15, N_))]
    p.box(-62, B+1, 6, -62, B+3, 6, PF); p.box(-66, B+1, 10, -65, B+5, 14, PF); p.box(-65, B+1, 11, -65, B+2, 13, "air"); p.set(-65, B+3, 12, "air"); [p.set(-65, B+3, b, esc(PF, f, True)) for b, f in ((11, N_), (13, S_))]; p.set(-65, B+1, 12, ob("gravats_1", E_)); p.set(-65, B+1, 11, "campfire[facing=east,lit=false]"); p.box(-64, B, 11, -64, B, 13, DF); [p.set(-64, B+4, b, dal(PF, True)) for b in range(10, 15)]
    sur(B+1, [(-57, 6, "lit_casse_tete", N_), (-57, 7, "lit_casse_pied", N_), (-58, 6, coffre(S_), 0), (-61, 6, "etagere_livres_fort", S_), (-62, 6, "etagere_livres_fort", S_), (-63, 6, "etagere_livres_fort", S_), (-60, 13, "bureau_fort", N_), (-59, 13, "bureau_fort", N_), (-60, 15, "chaise_renversee", E_), (-57, 16, "etagere_minerai", N_), (-58, 16, "caisse_cassee", N_), (-61, 16, coffre(N_), 0), (-62, 16, "tonneau_fort", N_), (-63, 16, "tonneau_casse", N_), (-66 if 0 else -65, 8, "ossements", E_), (-61, 9, "planche_cassee", N_), (-56, 14, "gravats_2", N_), (-59, 9, "tas_livres", N_), (-55, 15, "etendard_brise", O_), (-62, 9, "chaise_renversee", E_), (-57, 12, "caisse_cassee", O_), (-58, 11, "gravats_1", N_), (-62, 13, "tabouret_fort", N_), (-60, 11, "pioche_sol", N_), (-64, 15, "caisse_fort", N_), (-56, 11, "planche_penchee" if 0 else "gravats_3", N_), (-61, 12, "pile_livres", E_)]); sur(B+2, [(-61, 6, "etagere_livres_fort", S_), (-62, 6, "pile_livres", S_), (-60, 13, "livre_carte", N_), (-59, 13, "bougies", N_), (-57, 16, "balance_or", N_)]); p.box(-63, B+2, 6, -63, B+2, 6, "air"); loque(p, -59, B+2, 16, "north", "loque_rayee") if 0 else loque(p, -60, B+2, 16, "north", "loque_petite"); p.set(-65, B+4, 12, ob("hampe_murale", E_)) if 0 else None; [p.get(a, B+4, b) <= 1 and p.set(a, B+4, b, "cobweb") for a, b in ((-55, 6), (-66, 16), (-66, 7), (-55, 16))]; piece(nom+" contremaitre", p, -58, B+1, 10, 1)
    # --- la branche condamnee
    [p.set(a, B+y, -2, ob("planches_clouees", S_)) for a, y in ((-51, 1), (-50, 2), (-49, 1), (-48, 2), (-47, 1), (-51, 3), (-48, 3))]; pose(B, [(-50, -6, "ossements", N_), (-48, -7, "gravats_3", N_), (-49, -8, "pierre_tombee_3", N_), (-50, -4, "pioche_sol", E_)]); [p.get(a, B+4, b) <= 1 and p.set(a, B+4, b, "cobweb") for a, b in ((-48, -4), (-50, -7))]
    # --- le puits : l'echelle et sa chevre, depuis la galerie de la mine
    p.box(3, B+1, 23, 7, 0, 27, RG) ; p.box(4, B+1, 24, 6, 0, 26, "air"); p.box(4, B+1, 27, 6, B+4, 27, "air"); [p.set(5, y, 24, "ladder[facing=south]") for y in range(B+1, 1)]; [p.set(a, 0, b, po("x" if b in (23, 27) else "z", "miel")) for a in range(3, 8) for b in range(23, 28) if (a in (3, 7) or b in (23, 27)) and p.get(a, 0, b) > 1]; [p.set(a, y, b, po("x" if b in (23, 27) else "z", "miel")) for y in (-4, -8) for a in range(3, 8) for b in range(23, 28) if (a in (3, 7) or b in (23, 27))]
    for a in (3, 7):
        for b in (23, 27): p.box(a, 1, b, a, 5, b, po("y", "miel")); p.set(a, 4, b, ob("poutre_ferree_miel"))
        p.box(a, 6, 23, a, 6, 27, po("z", "miel")); [p.set(a, 1, b, ob("garde_corps_miel", "east")) for b in (24, 25, 26)]
    p.box(2, 7, 25, 8, 7, 25, po("x", "miel")); [p.set(a, 1, 27, ob("garde_corps_miel", "north")) for a in (4, 5, 6)]; [p.set(a, 1, 23, ob("garde_corps_miel", "north")) for a in (4, 6)]; p.box(5, 1, 23, 5, 3, 24, "air"); p.set(5, 6, 25, ob("tambour_treuil", N_)); [p.set(5, y, 25, "o:grosse_chaine[facing=north]") for y in range(-5, 6)]; p.set(5, -6, 25, ob("creuset_suspendu" if 0 else "caisse_or", N_)); p.set(4, 5, 23, LAP) if 0 else None; piece(nom+" puits", p, 5, B+1, 28, 1)
    # --- l'escalier du fond, et le second niveau
    T2 = boyau(p, [(29, 4), (30, 4), (30, -7), (12, -7)], Y2, 2, 4, 2601, .14, 6, ((30, -7), (30, 4))); T3 = boyau(p, [(30, -8), (30, -15)], Y2, 2, 4, 2603, .30, 5); T4 = boyau(p, [(-12, -7), (-26, -7), (-26, 8)], Y2, 2, 4, 2605, .12, 6, ((-26, -7),)); T5 = boyau(p, [(-26, 9), (-26, 18)], Y2, 2, 4, 2607, .08, 5, feux=0, casse=.5); T6 = boyau(p, [(-27, -7), (-29, -7)], Y2, 1, 4, 2609, .1, 9)
    for k in range(9): p.box(20+k, B-k-2, 2, 20+k, B-k, 6, RG); p.box(20+k, B+1-k, 3, 20+k, B+5-k, 5, "air"); [p.set(20+k, B-k, b, esc(PF, O_)) for b in (3, 4, 5)]; [p.get(20+k, y, b) == 0 and p.set(20+k, y, b, tb_(LEST)) for b in (1, 2, 6, 7) for y in range(B-k-1, B+8-k)]; [p.get(20+k, B+6-k+j, b) == 0 and p.set(20+k, B+6-k+j, b, tb_(LEST)) for b in range(2, 7) for j in (0, 1)]; k in (1, 7) and p.set(20+k, B+3-k, 3, LAM+"[facing=south]")
    v = Vol(p, 25, Y2, -21, 35, Y2+8, -9); filons_(v, .40, 2611); pose(Y2, [(29, -16, "tas_or", N_), (31, -15, "seau_minerai", N_), (28, -13, "gravats_3", N_), (32, -12, "pioche_mur", O_), (32, -10, "caisse_or", N_)]); [p.get(a, Y2+2, b) <= 1 < p.get(a, Y2+2, b-1) and p.set(a, Y2+2, b, ob("pioche_plantee", S_)) for a in (29, 30, 31) for b in (-17, -18, -16)]; rr_(30, -9, 30, -14, Y2, 1); p.set(30, Y2+1, -13, ob("wagonnet_or", N_))
    # la grande veine : une salle de piliers, tout en or
    v = Vol(p, -18, Y2-4, -21, 18, -11, 8); n = v.bruit(5., 2621); d = (v.a/14.)**2+((v.b+7)/10.5)**2+.28*n; pil = np.zeros_like(d, bool)
    for a, b in ((-6, -11), (6, -10), (-3, -2), (7, -3)): pil |= np.hypot(v.a-a, v.b-b)+n*.9-np.abs(v.y-(Y2+3.5))*.35 < 1.3
    air = (d < 1) & (v.y > Y2) & (v.y <= Y2+2.2+4.4*np.sqrt(np.maximum(0, 1-np.clip(d, 0, 1)))) & ~pil; creuser(v, air, LEST, 2); sol_mine(v, (v.y == Y2) & (d < 1.1) & (v.lire() != 1), 2623); filons_(v, .38, 2622); rr_(12, -7, -12, -7, Y2, 1)
    for a, b in ((-9, -4), (9, -12), (1, -13), (-9, -12), (2, 0)):   # les etais
        t = next((y for y in range(Y2+2, Y2+9) if p.get(a, y, b) > 1), None)
        if p.get(a, Y2+1, b) <= 1 and t: p.box(a, Y2+1, b, a, t-2, b, ob("etai_mine")); p.set(a, t-1, b, ob("etai_chapeau"))
    pose(Y2, [(3, -7 if 0 else -5, "wagonnet_renverse", N_), (-4, -6, "tas_or", N_), (0, -11, "tas_or", N_), (-1, -12, "tas_or", N_), (4, -12, "pierre_tombee_2", N_), (10, -4, "caisse_or", N_), (10, -5, coffre(O_), 0), (9, -2, "tas_or", N_), (-10, -9, "seau_minerai", N_), (-7, -3, "gravats_3", N_), (3, -2, "caisse_charbon", N_), (4, -1, "tonneau_fort", N_), (0, -2, "tas_or_petit", N_), (-2, -14, "pelle_mur", S_), (5, -13, "gravats_1", N_)]); p.set(5, Y2+1, -7, ob("wagonnet_or", E_)); p.set(-8, Y2+1, -7, ob("wagonnet_pierre", E_)); [p.get(a, Y2+1, b) <= 1 and p.get(a, Y2+2, b) <= 1 and (p.set(a, Y2+1, b, PF), p.set(a, Y2+2, b, LAN)) for a, b in ((0, -9), (8, -7+2), (-9, -6+1), (1, -4), (4, -14), (-5, -14))]
    for a in range(-13, 14, 2):
        for b0_, s in ((-7, -1), (-7, 1)):
            b = next((b for b in range(b0_, b0_+s*14, s) if p.get(a, Y2+2, b) > 1), None)
            if b is not None and hb(.55) and p.get(a, Y2+2, b-s) <= 1 and PAL[p.get(a, Y2+2, b)].startswith("o:roc"): p.set(a, Y2+2, b-s, ob("pioche_plantee", S_ if s < 0 else N_))
    piece(nom+" grande veine", p, 0, Y2+1, -6, 2); piece(nom+" front de taille", p, 30, Y2+1, -11, 2)
    # l'echelle derobee : du second niveau a la salle effondree
    p.box(-31, Y2+1, -7, -31, B, -7, RG); p.box(-30, B-4 if 0 else Y2+4, -7, -30, B+2, -7, "air"); [p.get(-30+i, y, -7+k) == 0 and p.set(-30+i, y, -7+k, tb_(LEST)) for i in (-1, 0, 1) for k in (-1, 0, 1) for y in range(Y2+5, B)]; [p.set(-30, y, -7, "ladder[facing=east]") for y in range(Y2+1, B+1)]; p.box(-32, B+1, -7, -30, B+3, -6, "air"); [p.get(-32+i, B, -7+k) <= 1 and p.set(-32+i, B, -7+k, RG) for i in range(3) for k in (0, 1) if (i, k) != (2, 0)]
    # la galerie noyee, et le coffre oublie
    v = Vol(p, -34, Y2-4, 8, -18, Y2+9, 31); d = np.hypot(v.a+26, (v.b-23))+v.bruit(3.5, 2631)*1.1; air = (d < 4.8) & (v.y > Y2) & (v.y <= Y2+5.4-np.maximum(0, d-3)); creuser(v, air, LEST, 2); sol_mine(v, (v.y == Y2) & (d < 5.5), 2635); w = v.lire(); n = v.bruit(2.4, 2633); eau = (v.y == Y2) & (w > 1) & (v.b >= 10) & (np.roll(v.lire(), -1, 1) <= 1) & ((np.abs(v.a+26) >= 1) & (n > -.25) & (v.b < 19) | (d < 4.4) & (d > 2.2) & (v.b > 19)); v.mettre(eau, "water"); v.melange((v.y < Y2) & (v.y > Y2-3) & (v.lire() <= 1), LEST); filons_(v, .16, 2634)
    [p.set(-26, Y2, b, PM) for b in range(18, 22)]; sur(Y2+1, [(-26, 25, coffre(N_), 0), (-25, 24, "ossements", E_), (-27, 24, "tas_or", N_), (-25, 25, "tas_or_petit", N_), (-27, 25, "pioche_mur", N_) if 0 else (-27, 25, "pierre_tombee_1", N_)]); p.set(-26, Y2, 25, RG); [p.set(a, Y2, b, RG) for a in (-27, -25) for b in (24, 25)]; p.set(-26, Y2, 24, RG); p.get(-28, Y2+1, 22) <= 1 and p.get(-28, Y2, 22) > 1 and p.set(-28, Y2+1, 22, LAN); [p.get(a, Y2+4, b) <= 1 and p.set(a, Y2+4, b, "cobweb") for a, b in ((-27, 21), (-25, 17))]; piece(nom+" coffre oublie", p, -26, Y2+1, 23, 1)
    # --- les voies, et ce qui traine le long des galeries
    voie(p, droite((-3, 34), (17, 34), (17, 4), (-49, 4), (-49, 26)), B+1); voie(p, droite((29, 4), (30, 4), (30, -7), (13, -7)), Y2+1) ; voie(p, droite((-13, -7), (-26, -7), (-26, 7)), Y2+1); p.set(0, B+1, 4, ob("wagonnet_or", E_)); p.set(-28, B+1, 4, ob("wagonnet_vide", E_)); p.set(17, B+1, 22, ob("wagonnet_pierre", S_))
    garni(p, T1, B, sauf=portes); garni(p, T2, Y2); garni(p, T4, Y2); garni(p, PU, B, 1, 4); RB.bit_generator.state = etat
def etendards_mine(p, BAS, ca, cb):
    """Les couleurs des pirates, apres la bataille : des bannieres en loques aux parois, des hampes brisees au sol. (Aucun tirage au sort : le reste de l'ile ne bouge pas.)"""
    def panneau_(a0, a1, b0, b1, y0, y1, da, db, n=2):   # une paroi macconee, et le vide devant
        p.box(a0, y0, b0, a1, y1, b1, PF)
        for a in range(a0, a1+1):
            for b in range(b0, b1+1):
                if (a*7+b*3) % 5 == 0: p.set(a, y1+1, b, dal(PF)) if p.get(a, y1+1, b) <= 1 else None
                for k in range(1, n+1):
                    if not (a0 <= a+da*k <= a1 and b0 <= b+db*k <= b1): [p.set(a+da*k, y, b+db*k, "air") for y in range(y0+1, y1+1) if PAL[max(1, p.get(a+da*k, y, b+db*k))].startswith(("o:roc_", "o:pierre_fort", "o:lierre", "o:liane", "o:grappe")) or p.get(a+da*k, y, b+db*k) == 0]
    # la galerie : quatre bannieres face a face, entre les cadres
    for b in (6, 18):
        for s in (-1, 1): panneau_(*sorted((s*8, s*9)), b-1, b+3, 1, 9, -s, 0, 1); loque(p, s*7, 3, b, "west" if s > 0 else "east", "loque_roue")
    # la caverne : le grand etendard royal au-dessus de l'arene, deux tentures de chaque cote
    panneau_(-45, -24, 20, 22, BAS, 8, 0, 1, 3); [p.box(a, BAS, b, a, BAS, b, DF) for a in range(-45, -23) for b in (23, 24, 25)]; [p.box(a, BAS+1, 23, a, 8+(a in (-42, -28)), 23, PF) for a in (-45, -42, -28, -24)]; p.box(-41, 7, 23, -29, 7, 23, po("x", "miel")); loque(p, -40, -8, 23, "north" if 0 else "south", "loque_royale"); loque(p, -44, -3, 23, "south", "loque_rayee"); loque(p, -27, -3, 23, "south", "loque_rayee"); [p.set(a, BAS+6 if 0 else -6, 24, LAM+"[facing=south]") for a in (-42, -28)]
    # en face, sous la passerelle : la banniere de l'arene
    panneau_(-32, -22, 62, 64, BAS, -2, 0, -1, 2); loque(p, -31 if 0 else -30, -12+0, 61, "north", "loque_arene"); [p.box(a, BAS+1, 61, a, -2, 61, PF) for a in (-32, -22)]; [p.set(a, -7, 60, LAM+"[facing=north]") for a in (-32, -22)]
    # le pilier de la grue, cote arene
    panneau_(-15, -14, 39, 45, BAS, -2, -1, 0, 2); loque(p, -16, -9, 41, "west", "loque_roue")
    # des tentures pendues au bord des passerelles
    def pendre(a, y, b0, n, W, HH, sens):   # cherche le bord du tablier, et pend l'etoffe juste devant
        L = [next((b for b in range(b0, b0+sens*26, sens) if p.get(u, y, b) > 1), None) for u in range(a, a+W)]
        if None in L: return
        b = (min(L) if sens > 0 else max(L))-sens
        if all(p.get(a+i, y-j, b) <= 1 and (V[I(*p.at(a+i, b))][p.y+y-j-Y0] == 1 or p.y+y-j > H[I(*p.at(a+i, b))]) for i in range(W) for j in range(HH)): loque(p, a, y-HH+1, b, "north" if sens > 0 else "south", n)
    for a in (-46, -38, -18, -10): pendre(a, 0, 46, "loque_rayee", 2, 6, 1)
    for a in (-50, -42, -34): pendre(a, 8, 47, "loque_petite", 1, 3, 1)
    for a in (20, 27, 34, 41): pendre(a, 0, -22, "loque_petite", 1, 3, 1)
    # quatre grands mats aux coins de l'arene, leur tenture en lambeaux
    for a, b, s, f in ((-41, 37, 1, "south"), (-14, 33, -1, "south"), (-39, 50, 1, "north"), (-17, 51, -1, "north")):
        L_ = [(a+s*i, y, b) for i in range(3) for y in range(BAS+1, BAS+10)]
        if any(p.get(*q) > 1 and not PAL[p.get(*q)].startswith(("o:feuilles", "o:gravats", "o:tas_or")) for q in L_): continue
        p.box(a, BAS+1, b, a, BAS+8, b, "o:poteau_fin[facing=north]"); p.set(a, BAS+1, b, po("y")); p.box(a, BAS+9, b, a+s*2, BAS+9, b, po("x")); loque(p, min(a+s, a+s*2), BAS+3, b, f, "loque_rayee"); p.get(a-s, BAS+1, b) <= 1 and p.set(a-s, BAS+1, b, ob("gravats_3"))
    # la chambre au tresor et la fonderie
    panneau_(-72, -71, 44, 50, 1, 7, 1, 0, 1); loque(p, -70, 1, 46, "east", "loque_roue"); loque(p, 10, 2, 21, "east", "loque_rayee")
    # les hampes : plantees de travers autour de l'arene, brisees au sol, et sur les murs
    def poser_(a, b, n, f, y1=None):
        y = y1 if y1 is not None else next((y for y in range(BAS+8, BAS-1, -1) if p.get(a, y, b) > 1), None)
        if y is not None and p.get(a, y, b) != pid("water") and p.get(a, y+1, b) <= 1 and p.get(a, y+2, b) <= 1: p.set(a, y+1, b, ob(n, f))
    for a, b, n, f in ((-40, 34, "etendard_plante", "south"), (-41, 46, "etendard_plante_b", "west"), (-35, 56, "etendard_plante", "north"), (-18, 54, "etendard_plante_b", "north"), (-15, 36, "etendard_plante", "east"), (-30, 28, "etendard_plante_b", "south"), (-20, 29, "etendard_plante", "south"), (-37, 30, "etendard_brise", "south"), (-20, 50, "etendard_brise", "west"), (-33, 52, "etendard_brise", "north"), (-16, 44, "etendard_brise", "east")): poser_(a, b, n, f)
    for a, b, n, f in ((-5, 7, "etendard_brise", "west"), (5, 20, "etendard_plante", "north"), (-5, 24, "etendard_plante_b", "north"), (-66, 50, "etendard_plante", "north"), (-66, 44, "etendard_plante_b", "south"), (24, 11, "etendard_brise", "south")): poser_(a, b, n, f, 0)
    for a, b, n, f in ((-9, -5, "etendard_plante", "north"), (8, -4, "etendard_plante_b", "north"), (14, -11, "etendard_brise", "north")): poser_(a, b, n, f, 0)
    [p.get(s*12, 7, -1) <= 1 and p.get(s*11, 7, 0) > 1 and p.set(s*11, 7, -1, ob("hampe_murale", "north")) for s in (-1, 1)]; [p.get(a, 5, 1 if 0 else b) <= 1 and p.set(a, 5, b, ob("hampe_murale", f)) for a, b, f in ((6, 2 if 0 else 24, "west"), (-6, 24, "east"))]
# ------------------------------------------------------------------------------------------------ l'arbre colossal
def colosse(x, y, z, nom="arbre colossal"):
    """L'arbre-monde de l'ile : un tronc creux ou tiendrait une maison, des racines en arches, une branche ou l'on marche, une couronne de cent cinquante blocs."""
    R = 84; g = Geant(x, y, z, R, 100, 4711, 12); r = g.r; ax = np.arange(-R, R+1); A, B, Y = np.meshgrid(ax, ax, np.arange(-12, 100), indexing="ij"); th = np.arctan2(B, A); rr = np.hypot(A, B); Rb = lambda y: 10.6+20.5*np.exp(-np.maximum(y, 0)/10.5)
    lob = (.17*np.exp(-np.maximum(Y, 0)/13)+.045)*(.55*np.cos(6*th+.6+Y*.02)+.35*np.cos(11*th+2+Y*.03)+.30*np.cos(17*th+1)); Rt = Rb(Y)*(1+lob); g.b[(rr <= Rt) & (Y <= 38)] = 1
    PORTES = (np.pi, np.pi/2, .10); sol = lambda a, b: int(H[I(x+a, z+b)])-y
    # les racines : elles suivent la pente, se tordent, plongent
    for k in range(17):
        t = k/17*6.283+.19+r.uniform(-.07, .07)
        if min(abs((t-q+np.pi) % (2*np.pi)-np.pi) for q in PORTES) < .20: continue
        L = r.uniform(46, 66); s = r.choice((-1, 1))*r.uniform(.10, .26); P_ = []
        for u, h in ((19, 11), (26, 7.6), (33, 5.2), (41, 3.6), (L-9, 1.6), (L, -2)): t2 = t+s*np.sin((u-19)/(L-19)*3.4); a, b = np.cos(t2)*u, np.sin(t2)*u; P_.append((a, (sol(a, b) if u > 24 else 0)+h, b))
        g.tube(P_, [4.6, 3.9, 3.2, 2.5, 1.6, .8], .9)
        for q in range(2):   # des radicelles
            i = 2+q; a, h, b = P_[i]; t3 = t+r.choice((-1, 1))*r.uniform(.5, 1.0); l = r.uniform(9, 16); e = (a+np.cos(t3)*l, 0, b+np.sin(t3)*l); g.tube([(a, h-1, b), (a+np.cos(t3)*l*.5, sol(a+np.cos(t3)*l*.5, b+np.sin(t3)*l*.5)+1.6, b+np.sin(t3)*l*.5), (e[0], sol(e[0], e[2])-1.4, e[2])], [2.0, 1.4, .7], .4)
    # deux racines font des arches au-dessus du chemin
    for r0, r1, t0, t1, h, e in ((33, 38, -.40, .36, 12.5, 2.9), (46, 52, -.33, .30, 11, 2.4), (30, 34, .62, .30, 9, 2.2)):
        P_ = []
        for u in np.linspace(0, 1, 7): t = np.pi+t0+(t1-t0)*u; q = r0+(r1-r0)*u; a, b = np.cos(t)*q, np.sin(t)*q; P_.append((a, sol(a, b)*(1-np.sin(np.pi*u))+sol(np.cos(np.pi)*q, 0)*np.sin(np.pi*u)-1.5+(h+1.5)*np.sin(np.pi*u)**.62, b))
        g.tube(P_, [e*1.25, e, e*.9, e*.85, e*.9, e, e*1.2], .7)
    # les branches maitresses, en S, et leurs nuages
    nu = []; col = lambda: 0 if r.random() < .80 else 1; TW = np.pi-.42
    for k in range(10):   # une sur deux file loin et bas, l'autre monte
        bas_ = k % 2 == 0; t = k/10*6.283+r.uniform(-.12, .12); L = r.uniform(60, 71) if bas_ else r.uniform(42, 55); h0 = 27+r.uniform(0, 4) if bas_ else 33+r.uniform(0, 4); s = r.uniform(-.30, .30); m = r.uniform(5, 11) if bas_ else r.uniform(18, 25); at = lambda u: (np.cos(t+s*np.sin(u*2.6))*L*u, h0+m*(u**.75)+3.4*np.sin(u*5.4), np.sin(t+s*np.sin(u*2.6))*L*u)
        g.tube([at(u) for u in (.08, .25, .42, .58, .74, .88, 1.)], [4.4, 3.5, 2.8, 2.3, 1.8, 1.3, .8], .9); a, h, b = at(1.); or_ = k in (3, 7); nu.append((a, h+2, b, r.uniform(11, 14), r.uniform(4.6, 6), 2 if or_ else col())); a, h, b = at(.76); nu.append((a, h+5.4, b, r.uniform(9, 12), 4.6, 3 if or_ else col()))
        for u, q in ((.45, 1), (.60, -1), (.78, 1)):
            a, h, b = at(u); t2 = t+q*r.uniform(.5, .95); l = r.uniform(14, 25); e = (a+np.cos(t2)*l, h+r.uniform(3, 9), b+np.sin(t2)*l); g.tube([(a, h, b), (a+np.cos(t2)*l*.5, h+r.uniform(0, 3), b+np.sin(t2)*l*.5), e], [2.2, 1.5, .8], .5); nu.append((e[0], e[1]+2, e[2], r.uniform(9, 12.5), r.uniform(4, 5.4), (2 if r.random() < .6 else 3) if or_ else col()))
    for k in range(7):   # le coeur de la couronne
        t = k/7*6.283+.3; l = r.uniform(12, 26); e = (np.cos(t)*l, 56+r.uniform(0, 9)-l*.12, np.sin(t)*l); g.tube([(np.cos(t)*3, 36, np.sin(t)*3), (np.cos(t)*l*.5, 47, np.sin(t)*l*.5), e], [3.6, 2.4, 1.1], .6); nu.append((e[0], e[1]+2, e[2], r.uniform(12, 15), r.uniform(5.4, 7), col()))
    for k in range(11):   # l'anneau du milieu : la couronne monte en dome
        t = k/11*6.283+.5; l = r.uniform(30, 40); nu.append((np.cos(t)*l, 55+r.uniform(-3, 4), np.sin(t)*l, r.uniform(10, 13), r.uniform(4.6, 6), 3 if k in (2, 8) else col()))
    for a, h, b, q, hh, c in nu: g.nuage(a, h, b, q, hh, c)
    # la branche ou l'on marche : droit vers la ville, au-dessus de l'ile
    CH = 34; dire = lambda s, w: (np.cos(TW)*s-np.sin(TW)*w, np.sin(TW)*s+np.cos(TW)*w); g.tube([(*dire(6, 0)[:1], 31, dire(6, 0)[1])]+[(dire(s, 1.6*np.sin(s*.11))[0], h, dire(s, 1.6*np.sin(s*.11))[1]) for s, h in ((14, 31), (24, 30.8), (34, 31.2), (44, 31.6), (52, 32))], [5.6, 5, 4.6, 4.2, 3.9, 3.4], .5)
    S_ = A*np.cos(TW)+B*np.sin(TW); W_ = -A*np.sin(TW)+B*np.cos(TW)-1.6*np.sin(S_*.11); bout = np.hypot(S_-53, W_); large = (S_ > 9) & (S_ < 54) & (np.abs(W_) <= 3.4) | (bout <= 6.4)
    g.b[large & (Y >= CH-3) & (Y <= CH-1) & (g.b == 0)] = 2 if abs(np.cos(TW)) > .7 else 3; ourlet = (hsh(np.floor(S_/3), np.floor(W_/9), 111) < .72); passe = ((S_ > 9) & (S_ < 54) & (np.abs(W_) <= 2.5) | (bout <= 5.3)); g.vide |= passe & (Y >= CH) & (Y <= CH+5); lisse = large & ~passe & (Y >= CH) & (Y <= CH+5); g.vide |= lisse & ~((Y == CH) & ourlet); g.b[lisse & (Y == CH) & ourlet] = 2; g.f[large & (Y >= CH-4) & (Y <= CH+7)] = -1; g.f[(S_ > 40) & (S_ < 84) & (np.abs(W_) < 14) & (Y > CH-10) & (Y < CH+9)] = -1
    for s, w, h, q, c in ((20, 9.5, 0, 6, 0), (30, -9.5, -1, 6.5, 0), (37, 9.5, 1, 5.5, 2), (24, -8.5, 6, 5, 0)): a, b = dire(s, w); a1, b1 = dire(s-6, np.sign(w)*2); g.tube([(a1, CH-2, b1), (a, CH+h, b)], [1.6, .9], .3); g.nuage(a, CH+h+1, b, q, 3.2, c, 3)
    g.f[(S_ > 8) & (np.abs(W_) < 4.6) & (Y > CH-5) & (Y < CH+7)] = -1
    # le creux : une salle ronde sous les racines, ses portes, sa cheminee de lumiere
    creux = np.minimum(21.5, Rb(Y)*(1+.6*lob)-3.8)*np.where(Y > 20, np.sqrt(np.maximum(0, 1-((Y-20)/8.)**2)), 1); salle_ = (Y >= 1) & (rr <= creux) & (Y <= 28); g.vide |= salle_; ch = np.hypot(A-3, B-2)+.5*noise(th*2., Y/6., 2470); chem = (ch < 4.1) & (Y > 18) & (Y < 99); g.vide |= chem & (Y < 47); g.f[(np.hypot(A-3, B-2) < 5.2+np.maximum(0, Y-50)*.10)] = -1; g.b[(np.hypot(A-3, B-2) < 4.6) & (Y >= 46)] = 0
    g.b[(rr <= 27) & (Y <= 0) & (rr <= creux[..., 13:14]+2.5)] = 0
    for t in PORTES: s, w = A*np.cos(t)+B*np.sin(t), -A*np.sin(t)+B*np.cos(t); fin = 62 if t == np.pi else 44; ga = H[x-R-X0:x+R+1-X0, z-R-Z0:z+R+1-Z0].astype(int)[..., None]-y; g.vide |= (s > 13) & (s < fin) & (Y > np.where(s > 26, ga, 0)) & (np.hypot(w, np.maximum(0, Y-np.where(s > 26, ga, 0)-5)) <= np.where(s > 30, 3.6, 4.2))
    for t, h, q in ((-2.25, 12, 3.2), (-.95, 11, 3.6), (1.0, 13, 2.8)): s, w = A*np.cos(t)+B*np.sin(t), -A*np.sin(t)+B*np.cos(t); g.vide |= (s > 6) & (s < 30) & (np.hypot(w, (Y-h-(s-12)*.12)*.8) <= q)
    USED[x-34-X0:x+35-X0, z-34-Z0:z+35-Z0] |= (rr[..., 0] <= 34)[R-34:R+35, R-34:R+35]; q = (rr[..., 0] <= 30); s_ = (slice(x-R-X0, x+R+1-X0), slice(z-R-Z0, z+R+1-Z0)); t_ = T[s_].copy(); rn = rnd[s_]; t_[q] = np.where(rn[q] < .42, pid("o:litiere_rouge"), np.where(rn[q] < .74, pid("o:litiere_orange"), pid("o:pave_feuilles"))); T[s_] = t_; H[s_] = np.where(rr[..., 0] <= 23, y, H[s_]); DEMI[s_] &= ~(rr[..., 0] <= 34); DEDANS[s_] |= (rr[..., 0] <= 25) | (np.abs(B[..., 0]) <= 4) & (A[..., 0] < 0) & (A[..., 0] > -60)
    CLAIRIERE[s_] |= rr[..., 0] < 60
    # le chemin d'arrivee, en pente douce, sous les deux arches
    x0, x1 = x-58, x-29; h0 = int(H[I(x0-3, z)])
    for a in range(x0, x1+1):
        hh = h0+(y-h0)*min(1, (a-x0)/(x1-x0-3)); s = np.floor(hh*2+.5)/2
        for b in range(-4, 5):
            i, k = I(a, z+b); v_ = s if abs(b) < 4 else s+float(RB.integers(0, 2)); H[i, k] = int(np.floor(v_)) if v_ % 1 == 0 or 1 else 0; DEMI[i, k] = (v_ % 1) > .2 and abs(b) < 4; T[i, k] = pid("o:pave_feuilles" if hb(.5) else "o:litiere_rouge" if hb(.6) else "o:pave_automne"); USED[i, k] = True; WL[i, k] = 0
    ga = H[s_].astype(int)[..., None]-y; g.vide |= (A < -26) & (A > -64) & (np.abs(B) <= 3.4) & (Y > ga) & (Y <= ga+6); g.b[(A < -18) & (A > -64) & (np.abs(B) <= 4) & (Y <= ga)] = 0
    for t in PORTES: s, w = A*np.cos(t)+B*np.sin(t), -A*np.sin(t)+B*np.cos(t); g.b[(s > 13) & (s < 44) & (np.abs(w) <= 4.4) & (Y <= ga)] = 0
    g.pose()
    # la rampe : une racine plate qui s'enroule autour du tronc jusqu'a la branche
    t0, t1 = np.pi+.33, 3*np.pi-.42; n = 900; ts = np.linspace(t0, t1, n); hs = np.linspace(0, 1, n)
    for _ in range(3): rad = np.where(1+33*hs < 3, 31.5, Rb(33*hs)*1.05+2.2); rad = np.minimum(rad, 31.5); d = np.r_[0, np.cumsum(rad[1:]*np.diff(ts))]; hs = d/d[-1]
    cel = {}
    for t, u, q in zip(ts, hs, rad):
        for w in np.arange(-3.4, 3.21, .5):
            a, b = int(round(np.cos(t)*(q+w))), int(round(np.sin(t)*(q+w))); e = abs(w); k = (a, b, int(u*3)); (k not in cel or e < cel[k][0]) and cel.__setitem__(k, (e, w, u))
    rampe = {}
    for (a, b, _), (e, w, u) in cel.items():
        s = np.floor((1+(CH-1)*u)*2+.5)/2; rampe.setdefault((a, b), []).append((s, w))
    EC = "o:ecorce_colosse"
    for (a, b), L in rampe.items():
        i, k = I(x+a, z+b)
        for s, w in L:
            j = y+int(np.floor(s)); ds = s % 1 > .2; dehors = w > 1.9; dedans = w < -2.1
            for q in range(0, 5): not dedans and j+q > H[i, k] and (V[i, k, j+q] > 1) and V[i, k].__setitem__(j+q, 1)
            for q in range(1, 5 if not dehors else 4): j-q > H[i, k]-1 and V[i, k, j-q] <= 1 and V[i, k].__setitem__(j-q, pid(EC))
            if dehors: V[i, k, j] = pid(EC); ds and V[i, k].__setitem__(j+1, pid(dal(EC)))
            elif ds and not dedans: V[i, k, j] = pid(dal(EC))
    # au sol et sur l'ecorce : lierre, champignons, rochers, feuilles
    for _ in range(150):
        t, q = RB.random()*6.283, RB.uniform(24, 60); a, b = int(np.cos(t)*q), int(np.sin(t)*q); i, k = I(x+a, z+b)
        if abs(b) < 6 and a < 0 or USED[i, k] and q > 34 or WL[i, k] or V[i, k, H[i, k]+1] > 1: continue
        w = RB.random(); j = int(H[i, k])+1
        if w < .55:
            c = int(RB.integers(1, 4)); hh = int(RB.integers(1, 4)); [V[i+u, k+v].__setitem__(slice(int(H[i+u, k+v])+1, j+hh+1), pid(RG if hb(.7) else RM)) or hb(.5) and V[i+u, k+v].__setitem__(j+hh, pid(tb_(["o:mousse_roc", "o:gazon_feuilles_roc", "o:gazon_or_roc"]))) for u in range(c) for v in range(c) if V[i+u, k+v, j] <= 1 and not USED[i+u, k+v]]
        elif w < .75: V[i, k, j] = pid(ob("grand_champignon", tb_(NSEW)))
        else: V[i, k, j] = pid(ob("champignons_rouges", tb_(NSEW)))
    for _ in range(70):
        t, q = RB.random()*6.283, RB.uniform(15, 21); a, b = int(np.cos(t)*q), int(np.sin(t)*q); i, k = I(x+a, z+b); w = RB.random()
        if min(abs((t-u+np.pi) % (2*np.pi)-np.pi) for u in PORTES) < .30 or V[i, k, y+1] > 1: continue
        if w < .32: V[i, k, y+1] = pid(tb_([RG, RM, PF])); V[i, k, y+2] = pid(LAN) if hb(.5) else 1
        elif w < .5: V[i, k, y+1] = pid(ob("grand_champignon", tb_(NSEW)))
        elif w < .66: V[i, k, y+1] = pid(ob("champignons_rouges", tb_(NSEW)))
        else: V[i, k, y+1] = pid("o:"+tb_(["fougere_olive_a[facing=north]", "fougere_or_a[facing=east]", "touffe_olive", "touffe_or", "touffe_olive_basse"]))
    p = P(x, y, z, 0); v = Vol(p, -34, 0, -34, 34, 32, 34); w = v.lire(); orner(v, (w <= 1) & (v.j > H[v.i, v.k]), .30, .9, .030, 0, ("olive", "or", "rubis"))
    q = Vol(p, -56, CH, -10, -8, CH+3, 34); w = q.lire(); so = V[q.i, q.k, q.j-1]; q.melange((w <= 1) & np.isin(so, [pid(EC+s) for s in ("", "_x", "_z")]) & (RB.random(w.shape) < .62), [f"o:feuilles_tombees_{k}[facing={f}]" for k in (1, 2, 3) for f in ("north", "east")])
    for a, b in ((3, 2), (5, 4), (2, 0), (1, 4), (6, 1)): rais(p, a, b, 52, 1)
    a, b = dire(53, 0); i, k = I(x+a, z+b); [V[i+u, k+v_].__setitem__(y+CH, pid(ob("banc_dos", "west"))) for u, v_ in ((2, -1), (2, 0))]; LOGIS.append((nom+" salle", x, y+1, z, 3)); LOGIS.append((nom+" belvedere", int(x+a), y+CH, int(z+b), 2)); LOGIS.append((nom+" porte sud", x, y+1, z+27, 2)); ARENES.append((nom, x, y+1, z, 17))
