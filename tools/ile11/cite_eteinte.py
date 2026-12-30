"""La cite eteinte, au fond de la grotte de cristal : un peuple venu par la mer a porte le feu sous la montagne et a voulu y vivre. Une porte taillee au bord du lac, une rue, une source
sous un puits de jour, des maisons en terrasses, des jardins morts, un cimetiere, des tombeaux dans la paroi, une necropole a colonnes et la chambre du dernier roi.
Tous les feux sont morts ; il ne reste que la lueur du cristal, qui a pousse a travers les maisons. Repere : la source en (CX, CZ), le sol a Y1."""
from ruines import *
from arbres_poses import MODELES
CX, CZ, Y1 = -62, -434, 108; ZN = -399; PA, PM, DA = "o:pierre_antique", "o:pierre_antique_moussue", "o:dallage_antique"; RC = np.random.default_rng(4207); SG = ("soleil", "vague", "poisson", "porteur", "barque", "cristal", "flamme", "oeil")
gr = lambda n: f"o:pierre_gravee_{SG[n % 8] if isinstance(n, int) else n}"; ha = lambda p=.5: RC.random() < p; pa = lambda: PM if ha(.13) else PA
def relief(s):
    """Avant de creuser : la grande salle, ses deux terrasses au nord, celle de l'ouest, et le couloir qui vient du lac."""
    d = s.salle(CX, CZ, 39, 31, Y1+1, 31); ici = (d < 1) & (s.X < -20); s.cite = ici; F = np.where(s.n1 > 1.05, Y1+1., Y1); n = s.n2*1.5
    F = np.where(s.X < CX-23+n, Y1+4., F); F = np.where(s.Z < CZ-13+n, Y1+4., F); F = np.where(s.Z < CZ-21+n, Y1+8., F); s.F = np.where(ici, F, s.F); s.C = np.where(ici, np.maximum(s.C, s.F+6), s.C); s.bati = np.zeros_like(s.M)
    s.galerie([(-5, -430, 108), (-14, -430, 108), (-26, -430, 108), (-40, -431, 108), (-52, -433, 108)], 3., 7.5, 2.3)
def vide(s, p, a0, y0, b0, a1, y1, b1):
    """Creuse une piece dans la roche et la compte dans la grotte."""
    p.box(a0, y0, b0, a1, y1, b1, "air"); q = p.rect(a0, b0, a1, b1); r = (slice(q[0].start-s.s[0].start, q[0].stop-s.s[0].start), slice(q[1].start-s.s[1].start, q[1].stop-s.s[1].start)); s.vide[r][..., p.y+y0-Y0:p.y+y1-Y0+1] = True; n = ~s.M[r]; s.bas[r] = np.where(n | (s.bas[r] >= p.y+y0), p.y+y0-1, s.bas[r]); s.haut[r] = np.where(n, p.y+y1, np.maximum(s.haut[r], p.y+y1)); s.M[r] = True; s.bati[r] = True
def piece(s, nom, x, y, z, t=0):
    """Pose une piece taillee (tools/vege/temples.py) sous terre : la ou il y a du vide, et elle passe devant les objets legers."""
    mo = MODELES["rui_"+nom]; c = mo.cases.copy(); t %= 4
    for _ in range(t): c = np.stack([-c[:, 2], c[:, 1], c[:, 0]], 1)
    for n, (a, h, b) in enumerate(c):
        i, k, j = a+x-X0, b+z-Z0, h+y-Y0; v = int(V[i, k, j])
        if v == 1 or v > 3 and mo.dur[n] and re.search("tessons|cendres|ossements|gravier|grappe|_dalle|stala", PAL[v]): V[i, k, j] = pid(mo.etat(int(n), t))
def pc(s, p, nom, a, b, y=1, t=0): x, z = p.at(a, b); piece(s, nom, x, p.y+y, z, t+p.r)
def pose(p, a, y, b, o):
    if p.get(a, y, b) == 1 and p.get(a, y-1, b) > 3: p.set(a, y, b, o); return True
ROC = ("o:falaise_grise", "tuff", "stone", "deepslate", "andesite", "tuff", "o:falaise_grise")
def roc(p, a, y, b): x, z = p.at(a, b); return ROC[int(np.clip((float(noise(np.array([(x+z)/4.]), np.array([(p.y+y)/3.]), 77)[0])*.6+.5)*7, 0, 6))]
def panneau(s, p, a, b0, b1, y0, y1, sg, signe=None):
    """Un panneau creuse dans un mur (a fixe) entre b0 et b1 : le fond recule d'un bloc, un signe au milieu, un appui, un linteau."""
    for b in range(b0, b1+1):
        for y in range(y0, y1+1): p.set(a, y, b, "air"); p.set(a+sg, y, b, pa())
        p.set(a, y0, b, dal(PA)); p.set(a, y1, b, dal(PA, True))
    signe and p.set(a+sg, (y0+y1)//2, (b0+b1)//2, gr(signe))
def rue(s):
    """Le dallage : la rue, le tour de la source ; il en manque, le gravier a repris sa place."""
    r = np.hypot(s.X-CX, s.Z-CZ); m = s.M & s.cite | (s.M & (s.X > -30) & (s.X < -13) & (np.abs(s.Z+430) < 5)); d = (s.PAS & m) | (m & (r < 12.5+.8*s.n1)); g = [pid(q) for q in (DA, "o:gravier_ely", PA, "tuff")]
    for i, k in zip(*np.nonzero(d)):
        y = s.bas[i, k]-Y0; u = rnd[s.s][i, k]+.18*s.n1[i, k]; s.V[i, k, y] = g[0 if u < .74 else 1 if u < .88 else 2 if u < .95 else 3]
        if s.V[i, k, y+1] > 3 and "dalle" in PAL[s.V[i, k, y+1]]: s.V[i, k, y+1] = pid(dal(DA))
def terrasses(s):
    """Les murs de soutien des terrasses, en pierre taillee, avec un rebord."""
    for i, k in zip(*np.nonzero(s.M & s.cite)):
        b = int(s.bas[i, k])
        for f, (dx, dz) in D4.items():
            a, c = i+dx, k+dz
            if not s.M[a, c] or not s.cite[a, c] or s.bas[a, c] >= b-1: continue
            for y in range(int(s.bas[a, c])+1, b+1): s.V[i, k, y-Y0] = pid(gr(int(i+k)//3) if y == b-1 and (i+k) % 6 == 0 else pa())
            if ha(.62) and s.V[i, k, b+1-Y0] == 1: s.V[i, k, b+1-Y0] = pid(dal(PA))
            y0 = int(s.bas[a, c]); u, w = a+dx, c+dz   # un contrefort de place en place
            if (i*abs(dz)+k*abs(dx)) % 6 == 0 and not s.PAS[a, c] and s.M[u, w] and s.bas[u, w] == y0 and not s.PAS[u, w] and b-y0 <= 4: s.V[a, c, y0+1-Y0:b-Y0] = pid(PA); s.V[a, c, b-Y0] = pid(esc(PA, {"north": "south", "south": "north", "east": "west", "west": "east"}[f])); s.V[u, w, y0+1-Y0] == 1 and s.V.__setitem__((u, w, y0+1-Y0), pid(esc(PA, {"north": "south", "south": "north", "east": "west", "west": "east"}[f])))
def marches(s, x, z, f, y0, y1, w=2):
    """Un escalier droit : il part de (x, z) au niveau y0 et monte vers f jusqu'au niveau y1 ; deux dés de pierre en bas, des vasques mortes dessus."""
    p = P(x, y0, z, {"south": 0, "west": 1, "north": 2, "east": 3}[f]); n = y1-y0
    for q in range(n+3):
        for a in range(-w-1, w+2):
            h = min(q+1, n); xx, zz = p.at(a, q); vide(s, p, a, h+1, q, a, h+5, q); p.box(a, 0, q, a, h-1, q, pa()); bord_ = abs(a) == w+1
            if q < n: p.set(a, h, q, pa() if bord_ else esc(PA, "south"))
            else: p.set(a, n, q, DA if ha(.8) else PA)
            if bord_ and q < n: p.set(a, h+1, q, dal(PA)) if ha(.8) else None
            i, k = s.ij(xx, zz); s.bas[i, k] = y0+h; s.PAS[i, k] = True
    for a in (-w-1, w+1): vide(s, p, a, 1, -1, a, 5, -1); p.box(a, 1, -1, a, 2, -1, pa()); p.set(a, 3, -1, N_("vasque_eteinte"))
def logis(s, x, z, y, r, w, d, h, ruine=.4, genre="maison", signe=None, etage=False):
    """Une maison : un socle, des piles aux coins, une corniche, un toit plat a poutres ; la ruine ronge les murs par le haut et fait tomber le toit. La porte regarde vers r (0 : le nord)."""
    p = P(x, y, z, r); vide(s, p, -1, 1, -2, w, h+5, d); g = int(RC.integers(1000)); n = lambda a, b: float(noise(np.array([a/2.6+g]), np.array([b/2.6]), 51)[0]); po = w//2; ou = {}
    for a in range(-1, w+1):
        for b in range(-1, d+1): xx, zz = p.at(a, b); i, k = s.ij(xx, zz); e = int(s.bas[i, k]); [V.__setitem__((xx-X0, zz-Z0, q-Y0), pid(PA)) for q in range(e, y)] if e < y else None; p.set(a, 0, b, DA if 0 <= a < w and 0 <= b < d and ha(.8) else pa()); s.bas[i, k] = y
    H2 = h*2-1 if etage else h
    for a in range(w):
        for b in range(d):
            m = a in (0, w-1) or b in (0, d-1); c = a in (0, w-1) and b in (0, d-1); k = np.clip(ruine*(1.15+1.5*n(a, b))-.28*c, 0, .82); hh = H2-k*H2; hi = int(hh)
            if not m: continue
            for q in range(1, hi+1): p.set(a, q, b, pa())
            if hi < H2 and hh-hi > .5: p.set(a, hi+1, b, dal(PA))
            ou[a, b] = hi
    dehors_ = [(a, -1, "south") for a in range(w)]+[(a, d, "north") for a in range(w)]+[(-1, b, "east") for b in range(d)]+[(w, b, "west") for b in range(d)]
    for a, b, f in dehors_:   # le socle en pente, la corniche
        u, v = min(max(a, 0), w-1), min(max(b, 0), d-1)
        if ha(.78) and not (b == -1 and abs(a-po) < 2): p.libre(a, 1, b, esc(PA, f))
        if ou[u, v] >= H2 and ha(.86): p.libre(a, H2, b, esc(PA, f, True))
        if etage and ou[u, v] >= h and ha(.8): p.libre(a, h, b, dal(PA, True))
    for a, b in ((-1, -1), (w, -1), (-1, d), (w, d)):   # les piles des coins
        q = ou[min(max(a, 0), w-1), min(max(b, 0), d-1)]; q > 1 and p.box(a, 1, b, a, max(1, q-1), b, PA); q > 1 and p.libre(a, max(2, q), b, dal(PA))
    # la porte, les fenetres
    p.box(po, 1, 0, po, 2, 0, "air"); vide(s, p, po, 1, -1, po, 3, -1); ou[po, 0] >= 3 and p.set(po, 3, 0, gr(signe or g)); [ou[po+q, 0] >= 2 and p.libre(po+q, 2, -1, N_("torchere_eteinte")) for q in (-1, 1)]
    for b_ in range(2, d-1, 3):
        for a in (0, w-1): ou[a, b_] >= 3 and (p.set(a, 2, b_, "air"), p.libre(-1 if a == 0 else w, 1, b_, dal(PA, True)))
    for a_ in range(2, w-1, 3): ou[a_, d-1] >= 3 and p.set(a_, 2, d-1, "air")
    if etage:
        for a in range(1, w-1):
            for b in range(1, d-1):
                if n(a+7, b) > -.35+ruine*.6: p.set(a, h, b, "spruce_planks" if ha(.7) else "spruce_slab[type=top]")
        for a in (1, w-2): p.get(a, h+2, 0) > 3 and p.set(a, h+2, 0, "air")
        p.box(w-2, 1, d-2, w-2, h, d-2, "ladder[facing=north]")
    # le toit plat : des poutres, des dalles, un grand trou
    for a in range(0, w):
        for b in range(0, d):
            q = n(a*1.3+20, b*1.3)
            if ou.get((0, b), 0) >= H2 and ou.get((w-1, b), 0) >= H2 and b % 2 == 1 and q > -.5: p.set(a, H2+1, b, "stripped_spruce_log[axis=x]") if 0 < a < w-1 or ha(.7) else None
            if q > -.55+1.7*ruine: p.libre(a, H2+(2 if ou.get((0, b), 0) >= H2 and b % 2 else 1), b, dal(PA)) if (p.get(a, H2, b) > 3 or p.get(a, H2+1, b) > 3) else None
            elif 0 < a < w-1 and 0 < b < d-1 and ha(.20): pose(p, a, 1, b, dal(PA) if ha() else N_("tessons"))
    # dedans, ce qu'ils ont laisse
    c = [(a, b) for a in range(1, w-1) for b in range(1, d-1) if not (a == po and b == 1)]; me = lambda a, b, o, f="north": pose(p, a, 1, b, N_(o, f))
    if genre in ("maison", "foyer"): me(1, d-2, "lit_antique_tete"); me(1, d-3, "lit_antique_pied"); me(po, d//2, "foyer_eteint"); me(w-2, 1, "table_antique"); me(w-2, 2, "tabouret_antique"); me(w-2, d-2, "etagere_antique")
    if genre == "atelier": me(1, d-2, "metier_brise"); me(2, d-2, "metier_brise"); me(w-2, d-2, "etagere_antique"); me(w-2, 1, "outils_abandonnes"); me(1, 1, "table_antique"); me(po, d//2, "lampe_huile")
    if genre == "reserve": [me(a, d-2, o) for a, o in zip(range(1, w-1), ("jarre", "jarre_brisee", "urne", "amphore", "jarre", "tessons"))]; pose(p, w-2, 1, 1, "barrel[facing=up]"); pose(p, 1, 1, 1, "@chest")
    if genre == "autel": me(po, d-2, "offrandes"); me(po-1, d-2, "lampe_huile"); me(po+1, d-2, "lampe_huile"); me(1, 1, "grand_brasero_eteint"); [p.get(q, 2, d-1) > 3 and p.set(q, 2, d-1, gr("flamme" if q == po else "porteur")) for q in (po-1, po, po+1)]
    for a, b in [c[q] for q in RC.permutation(len(c))[:3]]: me(a, b, ("tessons", "cendres", "jarre_brisee", "tessons")[int(RC.integers(4))])
    for a, b in ((1, 1), (w-2, d-2)): ha(.4) and p.libre(a, max(2, h-1), b, "cobweb")
    if genre != "ruine" and ha(.7): pose(p, po+(2 if ha() else -2), 1, -2, N_(("jarre", "brasero_eteint", "jarre_brisee", "urne")[int(RC.integers(4))]))
def bord_de_roche(s, x, z, dx, dz, w, y, h=6, n=60):
    """Le long d'une direction, la premiere distance ou la roche tient sur toute la largeur."""
    for t in range(n):
        ok = True
        for a in range(-w, w+1):
            i, k = s.ij(x+dx*t+dz*a, z+dz*t+dx*a)
            if not (4 < i < s.M.shape[0]-4 and 4 < k < s.M.shape[1]-4): return None
            if s.M[i, k] and s.bas[i, k] < y+h and s.haut[i, k] > y: ok = False; break
        if ok: return t
def tombe(s, x, z, r, y, genre="sarco_ferme", signe="soleil", grand=False):
    """Un tombeau taille dans la paroi : une facade a deux piliers et fronton, une petite chambre, son mort, ses urnes, la pierre ronde roulee a cote. (x, z) : un point de la salle ; r : le cote que regarde la facade."""
    dx, dz = ((0, 1), (-1, 0), (0, -1), (1, 0))[r]; w = 5 if grand else 4; t = bord_de_roche(s, x, z, dx, dz, w, y)
    if t is None: print("  tombe sans roche", x, z, r); return
    p = P(x+dx*t, y, z+dz*t, r); hf = 9 if grand else 8; vide(s, p, -w, 1, -5, w, hf+2, -1)
    for a in range(-w, w+1):
        for b in range(-5, 0): xx, zz = p.at(a, b); i, k = s.ij(xx, zz); e = min(int(s.bas[i, k]), y); p.box(a, min(0, e-y), b, a, 0, b, PA) if not s.PAS[i, k] else None; p.set(a, 0, b, DA if ha(.6) else "o:gravier_ely" if ha(.5) else PA); s.bas[i, k] = y
    p.box(-w-1, -1, 0, w+1, 0, 0, PA); [p.set(a, q, 0, pa() if abs(a) <= w and (q < 8 or abs(a) <= w-(q-7)*2+1) else roc(p, a, q, 0)) for a in range(-w-1, w+2) for q in range(1, hf+3)]
    for a in (-w, w, -2, 2): p.box(a, 1, -1, a, 5, -1, PA); p.set(a, 1, -1, PA); p.libre(a, 1, -2, esc(PA, "south")) if ha(.8) else None; p.set(a, 5, -1, gr("flamme") if abs(a) == 2 else PA); p.libre(a, 5, -2, esc(PA, "south", True))
    p.box(-w, 6, -1, w, 6, -1, PA); [p.set(a, 6, -1, gr(signe if a == 0 else "vague" if a % 2 else "oeil")) for a in range(-3, 4)]; [p.libre(a, 6, -2, dal(PA, True)) for a in range(-w, w+1) if ha(.85)]
    for q in range(3):   # le fronton, en gradins
        for a in range(-w+q*2, w+1-q*2): p.set(a, 7+q, -1, PA if abs(a) < w-q*2 else esc(PA, "east" if a < 0 else "west")) if ha(.93) else None
    vide(s, p, -3, 1, 2, 3, 4, 6); p.box(-4, 0, 1, 4, 0, 7, DA); [p.box(a, 1, 2, a, 5, 7, PA) for a in (-4, 4)]; p.box(-4, 1, 7, 4, 5, 7, PA); p.box(-4, 5, 1, 4, 5, 7, PA); p.box(-4, 1, 1, 4, 4, 1, PA); vide(s, p, -1, 1, -1, 1, 3, 1); [p.libre(a, 4, b, esc(PA, "west" if a < 0 else "east", True)) for a in (-3, 3) for b in range(2, 7)]
    pc(s, p, genre, -1, 5, 1, 0); [pose(p, a, 1, b, N_(o)) for a, b, o in ((-3, 6, "urne"), (3, 6, "urne"), (3, 5, "offrandes"), (-3, 3, "lampe_huile"), (3, 3, "ossements" if genre != "sarco_ferme" else "jarre"), (-3, 2, "tessons"))]; [p.set(a, 2, 7, gr(o)) for a, o in ((-2, "porteur"), (0, signe), (2, "barque"))]
    [p.libre(a, 3, -2, N_("torchere_eteinte")) for a in (-2, 2)]; pc(s, p, "meule", 3, -3, 1, 0) if grand or ha(.6) else pose(p, w-1, 1, -3, N_("brasero_eteint")); pose(p, -w+1, 1, -3, N_("brasero_eteint")); ha(.5) and pose(p, 2, 1, 5, "@chest")
def porte(s):
    """La porte de la cite, au bord du lac : deux colonnes, un linteau grave, deux veilleurs dont les vasques sont mortes."""
    p = P(-16, Y1, -430, 1); vide(s, p, -7, 1, -5, 7, 12, 0); 
    for a in range(-7, 8):
        for b in range(-5, 1): xx, zz = p.at(a, b); i, k = s.ij(xx, zz); e = int(s.bas[i, k]); s.LAC[i, k] or (p.box(a, min(0, e-Y1), b, a, 0, b, PA), p.set(a, 0, b, DA if ha(.75) else "o:gravier_ely"))
    for a in range(-8, 9):
        for q in range(0, 13): p.set(a, q, 1, pa() if abs(a) < 7 and q < 9 or abs(a) < 14-q and abs(a) < 7 else roc(p, a, q, 1)); p.set(a, q, 2, PA)
    vide(s, p, -2, 1, 1, 2, 6, 12); [p.box(a, 0, 3, a, 7, 12, PA) for a in (-3, 3)]; p.box(-3, 7, 1, 3, 7, 12, PA); p.box(-2, 0, 1, 2, 0, 12, DA); [p.libre(a, 6, b, esc(PA, "west" if a < 0 else "east", True)) for a in (-2, 2) for b in range(1, 13)]
    for b in range(3, 13, 3): [p.set(a, 3, b, gr(SG[(b//3+(a > 0)*4) % 8])) for a in (-3, 3)]; [p.libre(a, 4, b, N_("torchere_eteinte", "east" if a < 0 else "west")) for a in (-2, 2)]
    [p.set(a, 7, 0, gr(SG[a+3])) for a in range(-3, 4)]; [p.libre(a, 8, 0, dal(PA)) for a in range(-4, 5)]; [p.box(a, 1, 0, a, 6, 0, PA) for a in (-3, 3)]; [p.libre(a, 7, -1, dal(PA, True)) for a in range(-4, 5) if ha(.8)]
    [p.set(a, q, 0, gr("flamme") if q == 10 and a == 0 else PA) for q in (9, 10, 11) for a in range(-(12-q), 13-q) if ha(.92)]
    pc(s, p, "debout_a", -5, -2); pc(s, p, "rompue", 5, -2); pc(s, p, "tas_c", 6, -4); x, z = p.at(-3, -4)
def source(s):
    """La source, au milieu : un bassin rond sous le puits de jour ; c'est pour elle, et pour ce jour, qu'ils s'etaient arretes ici."""
    for x in range(CX-8, CX+9):
        for z in range(CZ-8, CZ+9):
            d = np.hypot(x-CX, z-CZ); i, k = s.ij(x, z); a, b = x-X0, z-Z0
            if d < 5.4: V[a, b, Y1-6-Y0:Y1-5-Y0] = pid(DA if (x+z) % 3 else "o:sable_luisant"); V[a, b, Y1-5-Y0:Y1+1-Y0] = 2; V[a, b, Y1+1-Y0:Y1+9-Y0] = 1; s.bas[i, k] = Y1-6; s.PAS[i, k] = True; H[a, b] = Y1-6 if s.ouvert[i, k] else H[a, b]
            elif d < 6.5: V[a, b, Y1-6-Y0:Y1+1-Y0] = pid(PA); V[a, b, Y1+1-Y0] = pid(PA if (x+z) % 2 else gr((x-z)//2)) if ha(.86) else pid(dal(PA)); V[a, b, Y1+2-Y0] = pid(dal(PA)) if ha(.35) else 1; s.bas[i, k] = Y1+1
    for r in range(4): p = P(CX, Y1, CZ, r); vide(s, p, 5, 1, 5, 9, 8, 9); p.box(6, 1, 6, 7, 1, 7, PA); [p.set(a, 2, b, dal(PA)) for a in (6, 7) for b in (6, 7)] if r % 2 else None; p.set(7, 2, 7, N_("grand_brasero_eteint")) if r % 2 == 0 else pc(s, p, "souche" if r == 1 else "rompue", 7, 7, 2)
    for r in range(4): p = P(CX, Y1, CZ, r); pose(p, 9, 1, 3, N_("tabouret_antique")); pose(p, -8, 1, 5, N_("jarre_brisee" if r % 2 else "cendres"))
def jardin(s, x, z, y, w, d):
    """Un jardin mort : la terre a seche dans ses bordures."""
    for a in range(w):
        for b in range(d):
            i, k = s.ij(x+a, z+b)
            if not s.M[i, k] or s.bas[i, k] != y or s.PAS[i, k] or s.V[i, k, y+1-Y0] != 1: continue
            bord_ = a in (0, w-1) or b in (0, d-1); s.V[i, k, y-Y0] = pid(PA if bord_ else "o:terre_seche" if (b % 2) else "coarse_dirt"); s.V[i, k, y+1-Y0] = pid(dal(PA) if bord_ and ha(.75) else "dead_bush" if b % 2 and ha(.55) and not bord_ else "air")
def necropole(s):
    """La necropole : un parvis, six colonnes et leur fronton brise, une nef a piliers bordee de tombeaux, la fresque, et au bout la chambre du roi."""
    Y2 = Y1+4; p = P(CX, Y2, ZN); vide(s, p, -13, 1, -9, 13, 21, 0)
    for a in range(-13, 14):   # le parvis
        for b in range(-9, 1): xx, zz = p.at(a, b); i, k = s.ij(xx, zz); p.box(a, -5, b, a, -1, b, PA); p.set(a, 0, b, DA if ha(.85) else PA); s.bas[i, k] = Y2
    for a in range(-14, 15): p.box(a, 0, 1, a, 22, 2, PA); top = 14+int(1.6*np.sin(a*.9)+1.2*np.cos(a*.37)); [p.set(a, q, 1, pa() if q <= top else roc(p, a, q, 1)) for q in range(1, 23)]; [p.libre(a, q, 0, roc(p, a, q, 0)) for q in range(top+2, 22) if float(noise(np.array([a/3.]), np.array([q/3.]), 78)[0]) > .05]; p.libre(a, 12, 0, esc(PA, "south", True)); p.libre(a, 13, 0, dal(PA))
    [pc(s, p, o, a, -3) for a, o in ((-10, "debout_a"), (-6, "debout_b"), (-2, "debout_a"), (2, "debout_b"), (6, "debout_a"), (10, "rompue"))]; [pc(s, p, o, a, -3, 10) for a, o in ((-10, "poutre_a"), (-6, "poutre_c"), (-2, "poutre_a"), (2, "poutre_b"), (6, "poutre_bout"))]; pc(s, p, "fronton", -10, -3, 13); pc(s, p, "tas_a", 10, -6); pc(s, p, "tombee_a", 5, -8); pc(s, p, "veilleur", -4, -7, 1, 2); pc(s, p, "veilleur_brise", 4, -7, 1, 2)
    [p.set(a, 8, 1, gr(SG[(a+8) % 8])) for a in range(-12, 13)]; [p.libre(a, 9, 0, dal(PA)) for a in range(-13, 14)]; [p.libre(a, 7, 0, dal(PA, True)) for a in range(-13, 14)]; [p.libre(a, 4, 0, N_("torchere_eteinte")) for a in (-8, -4, 4, 8)]; [p.box(a, 1, 0, a, 6, 0, PA) for a in (-3, 3)]; p.set(-11, 1, -7, N_("grand_brasero_eteint")); p.set(11, 1, -8, N_("grand_brasero_eteint"))
    # la nef
    L = 34; p.box(-9, 0, 2, 9, 13, L+3, PA); vide(s, p, -7, 1, 3, 7, 11, L); vide(s, p, -2, 1, 0, 2, 6, 3); p.box(-2, 0, 0, 2, 0, 3, DA); [p.set(a, 0, b, DA if ha(.84) else "o:gravier_ely" if ha(.6) else PA) for a in range(-7, 8) for b in range(3, L+1)]; [p.set(a, 6, b, esc(PA, "west" if a < 0 else "east", True)) for a in (-2, 2) for b in range(0, 4)]
    for b in range(3, L+1): [p.set(a, 11, b, esc(PA, "west" if a < 0 else "east", True)) for a in (-7, 7)]; b % 6 == 5 and [p.set(a, 11, b, PA) or p.set(a, 10, b, dal(PA, True)) for a in range(-6, 7)]
    for sg in (-1, 1):   # les murs de la nef : des pilastres, deux corniches, une rangee de signes
        for b in range(3, L+1): p.libre(sg*7, 10, b, esc(PA, "west" if sg < 0 else "east", True)); p.libre(sg*7, 5, b, dal(PA, True)) if ha(.9) else None; b % 2 == 0 and p.set(sg*8, 8, b, gr(b//2+(sg > 0)*3))
        for b in range(5, L+1, 6): p.box(sg*7, 7 if sg > 0 and b in (11, 17) else 1, b, sg*7, 9, b, PA); p.libre(sg*7, 1, b-1, esc(PA, "south")); p.libre(sg*7, 1, b+1, esc(PA, "north")); p.set(sg*7, 9, b, gr("flamme"))
    for n, b in enumerate(range(5, L, 6)):   # les piliers et, entre eux, les niches
        for a in (-5, 5):
            casse = (a, b) in ((5, 11), (5, 17), (-5, 29)); hp = int(RC.integers(2, 5)) if casse else 10; p.box(a, 1, b, a, hp, b, PA); sg = 1 if a < 0 else -1
            for (u, v), f in zip(((1, 0), (-1, 0), (0, 1), (0, -1)), ("west", "east", "north", "south")): p.libre(a+u, 1, b+v, esc(PA, f)); casse or p.libre(a+u, 10, b+v, esc(PA, f, True))
            if casse: p.set(a, hp+1, b, dal(PA)); pc(s, p, "tambour", a-sg, b+2); pc(s, p, "tas_b", a+sg*2, b-1)
            else: p.set(a, 6, b, gr(n*2+(a > 0))); p.libre(a+sg, 4, b, N_("torchere_eteinte", "east" if sg > 0 else "west"))
        if b+3 > L-2: continue
        for a, sg in ((-8, -1), (8, 1)):
            if b in (11,) and sg > 0 or b == 11: continue   # la travee de la fresque
            vide(s, p, min(a, a+sg*2), 1, b+1, max(a, a+sg*2), 3, b+5); p.box(min(a, a+sg*2), 0, b+1, max(a, a+sg*2), 0, b+5, PA); p.box(a+sg*3, 0, b, a+sg*3, 5, b+6, PA); p.box(min(a, a+sg*2), 4, b, max(a, a+sg*2), 5, b+6, PA); [p.box(min(a, a+sg*2), 1, q, max(a, a+sg*2), 4, q, PA) for q in (b, b+6)]; [p.set(a, 3, q, esc(PA, f, True)) for q, f in ((b+1, "north"), (b+5, "south"))]; p.set(a, 4, b+3, gr(n+(sg > 0)*3))
            x, z = p.at(a+sg, b+2); piece(s, ("sarco_ferme", "sarco_ouvert", "sarco_brise", "sarco_ferme")[(n+(sg > 0)) % 4] if (n+(sg > 0)) % 4 != 1 else "sarco_ferme", x, Y2+1, z, 1); pose(p, a, 1, b+5, N_(("urne", "offrandes", "ossements")[n % 3], "north"))
            for q in range(b+1, b+6, 2): p.set(a, 7, q, "air"); p.set(a+sg, 7, q, PA); s.V[(*s.ij(*p.at(a, q)), Y2+7-Y0)] = pid(N_(("urne", "lampe_huile", "ossements", "urne")[int(RC.integers(4))], "east" if sg < 0 else "west"))
    for i in range(9):   # la fresque, a droite en entrant ; en face, tous leurs signes
        for j in range(3): p.set(8, 5-j, 10+i, f"o:fresque_{i}{j}"); p.set(-8, 5-j, 10+i, gr((i+j*3) % 8) if ha(.93) else PA)
        p.libre(7, 6, 10+i, dal(PA, True)); p.libre(-7, 6, 10+i, dal(PA, True)); p.libre(7, 1, 10+i, dal(PA)) if i % 4 else p.libre(7, 1, 10+i, N_("brasero_eteint")); i in (1, 4, 7) and p.libre(-7, 1, 10+i, N_(("offrandes", "lampe_huile", "offrandes")[i//3]))
    for a, b, o in ((0, 6, "cendres"), (3, 9, "tessons"), (-3, 14, "ossements"), (2, 20, "jarre_brisee"), (-3, 25, "tessons"), (3, 30, "tessons")): pose(p, a, 1, b, N_(o))
    # la chambre du roi
    q = p.sub(0, 0, L+4); q.box(-11, -1, -1, 11, 16, 21, PA); vide(s, q, -9, 1, 0, 9, 13, 19); vide(s, p, -2, 1, L, 2, 6, L+4); p.box(-2, 0, L, 2, 0, L+4, DA); [p.set(a, 6, b, esc(PA, "west" if a < 0 else "east", True)) for a in (-2, 2) for b in range(L+1, L+4)]; [p.set(a, 7, L, gr(("flamme", "oeil", "flamme")[a % 3])) for a in range(-3, 4)]
    [q.set(a, 0, b, DA) for a in range(-9, 10) for b in range(0, 20)]; [q.set(a, 13, b, esc(PA, "west" if a < 0 else "east", True)) for a in (-9, 9) for b in range(20)]; [q.set(a, 13, b, esc(PA, "north" if b < 5 else "south", True)) for a in range(-8, 9) for b in (0, 19)]
    for a in range(-6, 7):
        for b in range(5, 16): m = max(abs(a), abs(b-10)-(-1)); q.set(a, 1, b, PA if abs(a) < 6 and 5 < b < 15 else esc(PA, "south" if b == 5 else "north" if b == 15 else "east" if a < 0 else "west"))
    for sg in (-1, 1):   # les murs de la chambre : pilastres, panneaux, corniche ; des arcs sous le plafond
        for b in (0, 3, 9, 10, 16, 19): q.box(sg*9, 1, b, sg*9, 12, b, PA); q.set(sg*9, 11, b, gr("oeil" if b in (9, 10) else "flamme")); [q.libre(sg*8, y, b, esc(PA, "west" if sg < 0 else "east", y > 1)) for y in (1, 12)]
        for b0, b1, g in ((1, 2, None), (4, 8, "cristal"), (11, 15, "barque"), (17, 18, None)): panneau(s, q, sg*10, b0, b1, 7, 10, sg, g)
        [q.libre(sg*9, 12, b, esc(PA, "west" if sg < 0 else "east", True)) for b in range(20)]; [q.libre(sg*9, 6, b, dal(PA, True)) for b in range(20)]
        for a0 in (3, 7): q.box(sg*a0, 1, 19, sg*a0, 12, 19, PA); q.set(sg*a0, 8, 19, gr("porteur"))
    for b in (3, 9, 10, 16): [q.set(a, 13, b, PA) for a in range(-8, 9)]; [q.libre(a*f, 12, b, esc(PA, "west" if f < 0 else "east", True)) for a in (7, 8) for f in (-1, 1)]
    [q.libre(a, 12, b, esc(PA, "north" if b == 0 else "south", True)) for a in range(-8, 9) for b in (0, 19)]
    pc(s, q, "gisant", -2, 9, 2); [pc(s, q, "veilleur", a, b, 1, t) for a, b, t in ((-7, 2, 3), (7, 2, 1), (-7, 17, 3), (7, 17, 1))]; [q.libre(a, 2, b, N_("grand_brasero_eteint")) for a in (-5, 5) for b in (6, 14)]; [q.set(a, 5, b, gr(SG[(b//2) % 8])) for a in (-10, 10) for b in range(1, 19, 2)]
    for a in (-10, 10):
        for b in (6, 13): f = 1 if a > 0 else -1; q.box(min(a, a+f), 1, b-1, max(a, a+f), 3, b+1, "air"); q.box(a+2*f, 0, b-2, a+2*f, 4, b+2, PA); q.box(a, 0, b-1, a+f, 0, b+1, PA) if f > 0 else q.box(a+f, 0, b-1, a, 0, b+1, PA); pose(q, a, 1, b, "@chest" if b == 6 else N_("offrandes", "west" if a > 0 else "east")); [pose(q, a, 1, b+u, N_("urne")) for u in (-1, 1)]
    for r_, a, b in ((0, -4, 19), (0, 4, 19)): q.libre(a, 4, b, N_("torchere_eteinte"))
    s.roi = q
def cimetiere(s):
    """Le cimetiere du bas, entre la source et la necropole : des steles, des tertres, des sarcophages ouverts."""
    for x, z, o, t in ((-82, -424, "stele_a", 2), (-78, -423, "stele_b", 2), (-74, -424, "stele_a", 2), (-81, -418, "stele_c", 2), (-77, -417, "stele_a", 2), (-52, -416, "stele_b", 2), (-48, -418, "stele_c", 2), (-45, -416, "stele_a", 2), (-76, -421, "sarco_ouvert", 1), (-51, -421, "sarco_brise", 1)):
        i, k = s.ij(x, z)
        if s.M[i, k] and not s.PAS[i, k]: piece(s, o, x, int(s.bas[i, k])+1, z, t); [s.mets(x+a, s.bas[s.ij(x+a, z+b)]+1, z+b, N_(m)) for a, b, m in ((-1, -2, "lampe_huile"), (1, -2, "offrandes" if ha() else "ossements")) if o[:2] == "st"]
def cite(s):
    """Tout poser, dans l'ordre : le sol, les terrasses, les maisons, la source, les morts."""
    rue(s); terrasses(s); T1, T2 = Y1+4, Y1+8
    marches(s, CX, CZ-11, "north", Y1, T1, 2); marches(s, CX+4, CZ-19, "north", T1, T2, 1); marches(s, CX-20, CZ+1, "west", Y1, T1, 1); necropole(s); marches(s, CX, ZN-14, "south", Y1, T1, 4); porte(s)
    # en bas, le long de la rue
    logis(s, -38, -444, Y1, 2, 7, 7, 4, .30, "maison", "poisson"); logis(s, -46, -427, Y1, 0, 7, 6, 4, .55, "atelier", "vague"); logis(s, -33, -427, Y1, 0, 6, 6, 4, .75, "ruine", "barque"); logis(s, -27, -437, Y1, 2, 6, 6, 4, .45, "reserve", "poisson")
    # la terrasse du nord, puis celle du haut
    logis(s, -49, -449, T1, 0, 7, 6, 4, .35, "maison", "soleil") if 0 else None
    logis(s, -46, -450, T1, 2, 7, 5, 4, .35, "maison", "soleil"); logis(s, -66, -450, T1, 2, 8, 5, 4, .25, "foyer", "flamme", True); logis(s, -77, -449, T1, 2, 6, 5, 4, .60, "atelier", "vague"); logis(s, -50, -458, T2, 2, 7, 5, 4, .50, "reserve", "cristal"); logis(s, -64, -458, T2, 2, 7, 5, 4, .20, "autel", "oeil")
    # la terrasse de l'ouest
    logis(s, -88, -446, T1, 1, 7, 6, 4, .30, "maison", "porteur"); logis(s, -89, -429, T1, 1, 7, 6, 4, .50, "maison", "soleil", True)
    source(s); cimetiere(s); jardin(s, -76, -458, T2, 8, 5); jardin(s, -44, -459, T2, 6, 5); jardin(s, -34, -452, T1, 7, 6)
    tombe(s, -84, -416, 1, T1, "sarco_ferme", "barque"); tombe(s, -40, -417, 3, Y1, "sarco_ferme", "porteur"); tombe(s, -48, -462, 2, T2, "sarco_ouvert", "soleil"); tombe(s, -80, -412, 0, Y1, "sarco_ferme", "poisson"); None; tombe(s, -40, -412, 0, Y1, "sarco_brise", "vague"); tombe(s, -70, -456, 2, T2, "sarco_ferme", "oeil", True); tombe(s, -88, -454, 1, T1, "sarco_ferme", "cristal")
    # de la poussiere d'histoire un peu partout
    c = np.argwhere(s.M & s.cite & ~s.PAS); O_ = ("tessons", "cendres", "tessons", "jarre_brisee", "ossements", "tessons", "urne", "outils_abandonnes")
    for i, k in c[RC.permutation(len(c))[:70]]: y = int(s.bas[i, k]); s.V[i, k, y+1-Y0] == 1 and s.V[i, k, y-Y0] > 3 and s.V[i, k, y+2-Y0] == 1 and s.V.__setitem__((i, k, y+1-Y0), pid(N_(O_[int(RC.integers(8))], NSEW[int(RC.integers(4))])))
def cristal_vainqueur(s):
    """Le cristal a pousse au travers : c'est lui qui eclaire, et c'est lui qui les a chasses."""
    for x, z, d, l, r, c, dy in ((-86, -447, (.6, 1., .35), 17, 2.1, "azur", -2), (-90, -442, (.9, .8, .1), 11, 1.5, "lilas", -1), (-36, -453, (-.5, 1., .3), 15, 1.9, "lilas", -2), (-32, -447, (-.7, 1., -.1), 10, 1.4, "azur", -1), (-80, -411, (.35, 1., -.45), 14, 1.8, "azur", -2), (-34, -421, (-.45, 1., -.25), 13, 1.7, "rose", -2), (-30, -425, (-.2, 1., .1), 8, 1.2, "lilas", -1), (-72, -447, (-.15, 1., .2), 9, 1.3, "rose", -1)): s.geant(x, s.sol(x, z)+dy if s.M[s.ij(x, z)] else Y1+3+dy, z, d, l, r, c)
    for x, z, d, l, r, c in ((-78, -434, (.2, -1, .1), 10, 1.6, "azur"), (-48, -440, (-.2, -1, -.1), 9, 1.5, "lilas"), (-60, -416, (.1, -1, -.3), 9, 1.4, "azur")): i, k = s.ij(x, z); s.geant(x, int(s.haut[i, k])+2, z, d, l, r, c)
    q = s.roi; y = q.y
    for a, b, d, l, r, c in ((0, 21, (.0, 1., -.30), 15, 2.2, "lilas"), (-4, 21, (-.25, 1., -.25), 11, 1.6, "azur"), (4, 21, (.3, 1., -.35), 11, 1.6, "rose"), (7, 19, (.1, 1., -.2), 6, 1.1, "azur")): x, z = q.at(a, b); s.geant(x, y-1, z, d, l, r, c)
    x, z = q.at(6, -14); s.geant(x, y-1, z, (-.35, 1., .15), 9, 1.5, "azur"); x, z = q.at(-6, -26); s.geant(x, y-1, z, (.4, 1., .3), 8, 1.3, "lilas")
    L = ("azur", "lilas", "rose"); s.grappes(CX, CZ, 44, .032, L); x, z = q.at(0, 14); s.grappes(x, z, 12, .05, L); x, z = q.at(0, -18); s.grappes(x, z, 20, .02, L)
    s.M &= ~s.bati   # ni stalactites ni lianes dans ce qui est bati
