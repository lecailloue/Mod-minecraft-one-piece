"""Les pieces de construction de l'ile d'automne : murs a colombages, toits d'or aux rives sombres, cheminees qui fument, auvents rayes, balcons, bannieres.
Une Maison est un rectangle ; ses murs s'appellent n (la facade), s, e, w ; u avance le long du mur."""
from flore import *
TO, PS, PM, PF, PFM, TC, LS, DF, RU, EC = (f"o:{q}" for q in ("tuile_or", "planches_sombres", "planches_miel", "pierre_fort", "pierre_fort_moussue", "platre_creme", "lattes_sombres", "dallage_fort", "toile_rubis", "toile_ecrue"))
BAR, FEN, LAN, LAP, LAM = "dark_oak_fence", "o:fenetre_or", "o:lanterne_fort[facing=north]", "o:lanterne_fort_pendue[facing=north]", "o:lanterne_fort_mur"
def po(ax="y", m="sombre"): return f"o:poutre_{m}[axis={ax}]"
def ob(n, f="north"): return f"o:{n}[facing={f}]"
RK = np.random.default_rng(2350); ha = lambda q=.5: RK.random() < q; tire = lambda L: L[int(RK.integers(len(L)))]
OPP = {"north": "south", "south": "north", "east": "west", "west": "east"}; COTE = {"n": (0, -1, "north"), "s": (0, 1, "south"), "e": (1, 0, "east"), "w": (-1, 0, "west")}
def drap(p, a, y, b, f, nom, W, HH):
    """Une banniere accrochee devant un mur ; f : ou elle regarde ; (a, y) : son coin bas du cote des petits nombres."""
    for i in range(W):
        for j in range(HH): k = W-1-i if f in ("north", "east") else i; p.set(a+(k if f in ("north", "south") else 0), y+HH-1-j, b+(k if f in ("east", "west") else 0), f"o:{nom}_{i}{j}[facing={f}]")
def dessin(p, a, y, b, f, nom, W, HH): drap(p, a, y, b, f, nom, W, HH)
def mat(p, a, y, b, h, grand=True, f="north"):
    """Un mat et son pavillon noir ; f : la face du pavillon ; il flotte vers la droite de qui le regarde."""
    p.box(a, y, b, a, y+h-1, b, "o:poteau_fin[facing=north]"); p.set(a, y+h, b, dal(PS)); n, W, HH = ("pavillon", 4, 2) if grand else ("petit_pavillon", 2, 1)
    dx, dz = {"north": (-1, 0), "south": (1, 0), "east": (0, -1), "west": (0, 1)}[f]
    for i in range(W):
        for j in range(HH): p.libre(a+dx*(i+1), y+h-1-j, b+dz*(i+1), f"o:{n}_{i}{j}[facing={f}]")
def lampadaire(p, a, b, y=1, h=3): p.set(a, y, b, "o:poteau_socle[facing=north]"); p.box(a, y+1, b, a, y+h-1, b, "o:poteau_fin[facing=north]"); p.set(a, y+h, b, LAN)
def borne_l(p, a, b, y=1): p.set(a, y, b, PF); p.set(a, y+1, b, LAN)
def auvent(p, a0, a1, y, b, prof=3, sens=-1, pied=True, bas=0, ax="x"):
    """Un auvent raye rouge et blanc qui descend du mur (b : la premiere rangee, dehors)."""
    pa = (lambda a, y_, b_, st: p.set(a, y_, b_, st)) if ax == "x" else (lambda a, y_, b_, st: p.set(b_, y_, a, st))
    for a in range(a0, a1+1):
        m = RU if (a-a0) % 2 == 0 else EC
        for k in range(prof): h = y*2-k; pa(a, h//2, b+sens*k, dal(m, h % 2 == 1))
        e = y*2-prof+1; pa(a, e//2, b+sens*(prof-1), m if e % 2 else dal(m)); e % 2 == 0 and pa(a, e//2-1, b+sens*(prof-1), dal(m, True))
    if pied:
        for a in (a0, a1):
            for q in range(bas+1, (y*2-prof+1)//2-(0 if (y*2-prof+1) % 2 else 1)): pa(a, q, b+sens*(prof-1), BAR)
def cheminee(p, a, b, y0, y1, w=2):
    """Un conduit de pierre, sa coiffe, et un feu cache dedans : il fume."""
    p.box(a, y0, b, a+w-1, y1-1, b+w-1, PF); p.box(a, y1, b, a+w-1, y1, b+w-1, PF)
    for i in range(-1, w+1):
        for k in range(-1, w+1):
            if i in (-1, w) or k in (-1, w): (i in (-1, w)) != (k in (-1, w)) and p.set(a+i, y1, b+k, esc(PF, {(-1, 0): "east", (w, 0): "west"}.get((i, 0)) if k not in (-1, w) else ("south" if k == -1 else "north"), True))
    p.box(a, y1+1, b, a+w-1, y1+1, b+w-1, dal(PF)); p.set(a+(w-1)//2, y1+1, b+(w-1)//2, "campfire[facing=north,lit=true]")
def toit(p, a0, b0, a1, b1, y, ax="x", mur=TC, ov=1, eg=1, m=TO, jusqua=None, poinçon=True, fenetre=False, sans=()):
    """Un toit a deux pans en tuiles d'or, rives de poutres sombres en escalier, pignons a colombages. jusqua(b, h) : vrai la ou un autre toit prend le relais."""
    S_ = (lambda a, h, b, st: p.set(a, h, b, st)) if ax == "x" else (lambda a, h, b, st: p.set(b, h, a, st)); (u0, u1, v0, v1) = (a0, a1, b0, b1) if ax == "x" else (b0, b1, a0, a1); F1, F2 = ("south", "north") if ax == "x" else ("east", "west"); lo, hi, i = v0-ov, v1+ov, 0; mil = (v0+v1)/2
    while lo <= hi:
        for u in range(u0-eg, u1+eg+1):
            if jusqua and jusqua(u, y+i): continue
            if lo == hi: S_(u, y+i, lo, dal(m)); S_(u, y+i-1, lo, m) if (u <= u0-eg+0 or u >= u1+eg) and 0 else None
            else: S_(u, y+i, lo, esc(m, F1)); S_(u, y+i, hi, esc(m, F2))
        for u in (u0-eg, u1+eg):
            if jusqua and jusqua(u, y+i-1) or (u < u0 and "0" in sans) or (u > u1 and "1" in sans): continue
            if lo != hi: S_(u, y+i-1, lo, esc(PS, F1, True)); S_(u, y+i-1, hi, esc(PS, F2, True))
            else: S_(u, y+i-1, lo, PS)
        if lo < v0+0 or hi-lo < 2: pass
        for u in (u0, u1):
            if jusqua and jusqua(u, y+i): continue
            for v in range(max(lo+1, v0), min(hi-1, v1)+1): S_(u, y+i, v, po("y") if abs(v-mil) < .6 and (v1-v0) % 2 == 0 or i == 0 and v in (v0, v1) else mur)
        lo += 1; hi -= 1; i += 1
    if poinçon:
        for u in (u0-eg, u1+eg):
            if not (jusqua and jusqua(u, y+i-1)) and not (u < u0 and "0" in sans) and not (u > u1 and "1" in sans): [S_(u, y+i-j, int(np.floor(mil)), "o:poteau_fin[facing=north]") for j in ((0, 1) if (v1-v0) % 2 == 0 else (0,))]
    return y+i-1
def croupe(p, a0, b0, a1, b1, y, m=TO, ov=1, coupe=99, fin=None):
    """Un toit a quatre pans, les aretes soulignees de poutres."""
    a0, b0, a1, b1 = a0-ov, b0-ov, a1+ov, b1+ov; i = 0
    p.murs(a0, y-1, b0, a1, y-1, b1, dal(PS, True))
    while a0 <= a1 and b0 <= b1 and i < coupe:
        if a0 == a1 or b0 == b1: p.box(a0, y+i, b0, a1, y+i, b1, dal(m) if a0 != a1 or b0 != b1 else m); i += 1; break
        p.box(a0, y+i, b0, a1, y+i, b0, esc(m, "south")); p.box(a0, y+i, b1, a1, y+i, b1, esc(m, "north")); p.box(a0, y+i, b0+1, a0, y+i, b1-1, esc(m, "east")); p.box(a1, y+i, b0+1, a1, y+i, b1-1, esc(m, "west")); a0 += 1; b0 += 1; a1 -= 1; b1 -= 1; i += 1
    return y+i
def degres(p, a0, a1, y, b, sens=1, m=PF, n=None, jambe=True, ax="x"):
    """Un perron : des marches qui montent vers sens, de y a 1."""
    f = {("x", 1): "south", ("x", -1): "north", ("z", 1): "east", ("z", -1): "west"}[(ax, sens)]
    for k in range(n or y):
        for a in range(a0, a1+1):
            c = (a, y-k, b-sens*k) if ax == "x" else (b-sens*k, y-k, a); p.set(*c, esc(m, f)); p.box(c[0], y-k+1, c[2], c[0], y+3, c[2], 'air'); jambe and [p.set(c[0], q, c[2], m) for q in range(0, y-k)]
def appentis(p, a0, a1, b0, n, y, d="w", m=TO):
    """Un toit en pente douce, par demi-blocs : part du mur en (a0, b0) et descend sur n rangees vers d."""
    dx, dz, f = COTE[d]; L = range(a0, a1+1)
    for k in range(n):
        h = 2*y-k
        for u in L:
            a, b = (b0+dx*k, u) if dx else (u, b0+dz*k); p.set(a, h//2, b, dal(m, h % 2 == 1)); u in (L[0], L[-1]) and p.set(a, h//2-(0 if h % 2 else 1), b, dal(PS, h % 2 == 0)) if 0 else None
    return (2*y-n+1)//2
class Maison:
    def __init__(s, p, a0, b0, a1, b1, y=0, hs=(5,), base=1, mur=TC, sol=None, pas=4, pierre=0, vide=True):
        """hs : la hauteur de chaque etage (plancher compris). pierre : combien d'etages du bas sont tout en pierre."""
        sol = sol or (PM if sum(p.at(a0, b0)) % 5 < 3 else "o:pave_automne"); s.p, s.a0, s.b0, s.a1, s.b1, s.y, s.hs, s.pas = p, a0, b0, a1, b1, y, hs, pas; s.pp = []; s.N = [y]; [s.N.append(s.N[-1]+h) for h in hs]; vide and p.box(a0+1, y+1, b0+1, a1-1, s.N[-1], b1-1, "air")
        0 <= y <= 3 and p.box(a0, min(0, y), b0, a1, y-1, b1, PF); p.box(a0, y, b0, a1, y, b1, sol); p.murs(a0, y, b0, a1, y, b1, PF); q = p.rect(a0-1, b0-1, a1+1, b1+1); USED[q] = True; DEDANS[p.rect(a0, b0, a1, b1)] = True; DEMI[q] = False
        for k, h in enumerate(hs):
            y0 = s.N[k]; m = PF if k < pierre else mur
            if k: p.box(a0, y0, b0, a1, y0, b1, PM); p.box(a0, y0, b0, a1, y0, b0, po("x")); p.box(a0, y0, b1, a1, y0, b1, po("x")); p.box(a0, y0, b0+1, a0, y0, b1-1, po("z")); p.box(a1, y0, b0+1, a1, y0, b1-1, po("z"))
            p.murs(a0, y0+1, b0, a1, y0+h-1, b1, m); k == 0 and base and p.murs(a0, y0+1, b0, a1, y0+base, b1, PF)
            if k >= pierre:
                e = 0 if k or not base else base
                for a in s.poteaux(a0, a1): p.box(a, y0+1+(e if a not in (a0, a1) else 0), b0, a, y0+h-1, b0, po()); p.box(a, y0+1+(e if a not in (a0, a1) else 0), b1, a, y0+h-1, b1, po())
                for b in s.poteaux(b0, b1): p.box(a0, y0+1+(e if b not in (b0, b1) else 0), b, a0, y0+h-1, b, po()); p.box(a1, y0+1+(e if b not in (b0, b1) else 0), b, a1, y0+h-1, b, po())
            else: p.coins(a0, y0+1, b0, a1, y0+h-1, b1, PF)
        yt = s.N[-1]; s.yt = yt; p.box(a0, yt, b0, a1, yt, b0, po("x")); p.box(a0, yt, b1, a1, yt, b1, po("x")); p.box(a0, yt, b0+1, a0, yt, b1-1, po("z")); p.box(a1, yt, b0+1, a1, yt, b1-1, po("z"))
    def poteaux(s, u0, u1): n = max(1, round((u1-u0)/s.pas)); return sorted({int(round(u0+(u1-u0)*i/n)) for i in range(n+1)})
    def ou(s, c, u, dehors=0): dx, dz, f = COTE[c]; return (u, s.b0-dehors if c == "n" else s.b1+dehors, f) if c in "ns" else (s.a0-dehors if c == "w" else s.a1+dehors, u, f)
    def set(s, c, u, y, st, dehors=0): a, b, f = s.ou(c, u, dehors); s.p.set(a, y, b, st.replace("@", f).replace("%", OPP[f]))
    def fen(s, c, u, et=0, w=2, h=2, dy=1, volets=True, fleurs=True, m=FEN):
        """Une fenetre eclairee, ses volets sombres et sa jardiniere ; u : le premier carreau."""
        y = s.N[et]+1+dy
        for i in range(w):
            for j in range(h): s.set(c, u+i, y+j, m+"[facing=@]")
        for i in range(-1, w+1): s.set(c, u+i, y+h, po("x" if c in "ns" else "z")) if y+h < s.N[et]+s.hs[et] else None
        if volets:
            for i in (-1, w): [s.set(c, u+i, y+j, "o:volet_sombre[facing=@]", 1) for j in range(h)]
        if fleurs: [s.set(c, u+i, y-1, "o:jardiniere_automne[facing=@]", 1) for i in range(w)]
    def porte(s, c, u, et=0, double=False, m="dark_oak_door", lampes=True, linteau=True, h=0):
        y = s.N[et]+1+h; ns = c in "ns"; et == 0 and s.pp.extend((c, u+i) for i in range(-1, 3 if double else 2)); L_ = [(u, "left" if c in "ne" else "right")]+([(u+1, "right" if c in "ne" else "left")] if double else [])
        for q, g in L_: s.set(c, q, y, f"{m}[facing=%,half=lower,hinge={g}]"); s.set(c, q, y+1, f"{m}[facing=%,half=upper,hinge={g}]")
        d = 2 if double else 1; [s.set(c, u+i, y+2, po("x" if ns else "z")) for i in range(-1, d+1)] if linteau else 0; [s.set(c, u+i, y+j, po()) for i in (-1, d) for j in (0, 1)]
        if lampes: [s.set(c, u+i, y+2, LAM+"[facing=@]", 1) for i in (-1, d)]
    def lampe(s, c, u, y): s.set(c, u, y, LAM+"[facing=@]", 1)
    def ban(s, c, u, y, nom="ban_rayee", W=1, HH=3): a, b, f = s.ou(c, u, 1); drap(s.p, a, y, b, f, nom, W, HH)
    def ouvre(s, c, u0, u1, y0, y1): a, b, _ = s.ou(c, u0); e, f, _ = s.ou(c, u1); s.p.box(a, y0, b, e, y1, f, "air")
    def balcon(s, c, u0, u1, et=1, prof=3, pieds=True, lampes=True, porte=None):
        """Une galerie de bois a l'etage, ses barrieres, ses poteaux et ses lanternes."""
        p, y = s.p, s.N[et]
        for k in range(1, prof+1):
            for u in range(u0, u1+1): s.set(c, u, y, PS if k == prof else PM, k)
        for u in range(u0, u1+1): s.set(c, u, y+1, BAR, prof)
        for k in range(1, prof): s.set(c, u0, y+1, BAR, k); s.set(c, u1, y+1, BAR, k)
        for u in sorted({u0, u1} | {u for u in range(u0, u1, 5) if (c, u) not in s.pp}):
            if pieds: [s.set(c, u, q, po(), prof) for q in range(1, y)]
            else: s.set(c, u, y-1, "o:console_bois[facing=@]", 1)
            if lampes and (u == u0 or u == u1 or ha(.6)): s.set(c, u, y+1, po(), prof); s.set(c, u, y+2, LAN, prof)
        if porte is not None: s.porte(c, porte, et)
    def auvent(s, c, u0, u1, y=4, prof=3, pied=True):
        a, b, _ = s.ou(c, u0, 1); auvent(s.p, u0, u1, y, b if c in "ns" else a, prof, -1 if c in "nw" else 1, pied, s.y, "x" if c in "ns" else "z")
    def toit(s, ax="x", **k): s.ax = ax; s.faite = toit(s.p, s.a0, s.b0, s.a1, s.b1, s.yt+k.pop("dy", 0), ax, **k); return s.faite
    def aile(s, c, u0, u1, prof=0, **k):
        """Un pignon qui coupe le grand toit (faitage du grand toit perpendiculaire a la facade c)."""
        lo = (s.b0 if c == "n" else s.b1) if c in "ns" else (s.a0 if c == "w" else s.a1); sg = -1 if c in "nw" else 1; f0 = lo+sg*prof; y = s.yt+k.pop("dy", 0); fond = (s.b0+s.b1)//2 if c in "ns" else (s.a0+s.a1)//2
        cache = lambda v, h: (v-(lo+sg))*-sg >= 0 and h <= y+(v-(lo+sg))*-sg-0 or (v-fond)*-sg > 0
        lo_, hi_ = min(f0, fond), max(f0, fond); return toit(s.p, *((u0, lo_, u1, hi_) if c in "ns" else (lo_, u0, hi_, u1)), y, "z" if c in "ns" else "x", jusqua=lambda v, h: cache(v, h), sans="1" if sg < 0 else "0", **k)
    def escalier(s, a, b, d="e", et=0, m=PM):
        """Un escalier droit entre deux planchers : il part de (a, b) et monte vers d ; la tremie laisse passer la tete."""
        dx, dz, f = COTE[d]; h = s.hs[et]; y = s.N[et]
        for k in range(h): x, z = a+dx*k, b+dz*k; s.p.box(x, y+1, z, x, y+h, z, "air"); s.p.set(x, y+1+k, z, esc(m, f)); k and s.p.box(x, y+1, z, x, y+k, z, PS if k < 2 else "air"); k > 1 and s.p.set(x, y+k, z, esc(m, OPP[f], True))
def puits(p, a, b):
    """Le puits couvert des places : margelle de pierre, quatre poteaux, toit d'or, seau au bout de sa chaine."""
    p.box(a-1, 0, b-1, a+1, 1, b+1, PF); p.box(a, -2, b, a, 1, b, "water"); p.set(a, -3, b, PF)
    for i in (-2, 2):
        for k in range(-1, 2): p.set(a+i, 1, b+k, PF); p.set(a+k, 1, b+i, PF)
    for i in (-2, 2):
        for k in (-2, 2): p.box(a+i, 1, b+k, a+i, 4, b+k, po()); p.set(a+i, 1, b+k, PF)
    p.murs(a-2, 5, b-2, a+2, 5, b+2, po("x")); [p.set(a+i, 5, b+k, po("z")) for i in (-2, 2) for k in range(-1, 2)]; toit(p, a-2, b-2, a+2, b+2, 6, "x", mur=PS, poinçon=False); p.box(a, 3, b, a, 7, b, "chain[axis=y]"); p.set(a, 2, b, "o:seau_puits[facing=north]"); [borne_l(p, a+i, b+k) for i in (-4, 4) for k in (-2,)]; USED[p.rect(a-4, b-4, a+4, b+4)] = True
def cageots(p, a, b, y=1, n=3, sens=(1, 0), L=("pommes", "courges", "legumes", "raisin", "poissons", "pains")):
    for i in range(n): q = tire(["tonneau_fort", "caisse_fort", "cageot", "cageot"]); p.libre(a+sens[0]*i, y, b+sens[1]*i, ob(q if q != "cageot" else "cageot_"+tire(L), tire(NSEW)))
def etal(p, a, b, w=5, d=3, L=("pommes", "courges", "legumes", "raisin"), h=4):
    """Un etal du marche : quatre poteaux, le toit de toile raye a deux pentes, des cageots en gradins, des lanternes."""
    USED[p.rect(a-1, b-1, a+w, b+d)] = True
    for i in (0, w-1):
        for k in (0, d-1): p.box(a+i, 1, b+k, a+i, h-1, b+k, po() if k == 0 else BAR)
    for i in range(-1, w+1):
        m = RU if i % 2 == 0 else EC; p.set(a+i, h, b-1, esc(m, "south")); p.set(a+i, h, b+d, esc(m, "north")); [p.set(a+i, h, b+k, m) if 0 else p.set(a+i, h+(0 if 0 else 1), b+k, dal(m)) for k in range(d)]
        for k in (0, d-1): p.set(a+i, h, b+k, m)
    for i in range(1, w-1): p.set(a+i, 1, b, ob("cageot_"+tire(L))); p.set(a+i, 1, b+1, "o:caisse_fort[facing=north]") if d > 3 else 0
    for k in range(1, d-1): p.set(a, 1, b+k, ob("cageot_"+tire(L), "west")); p.set(a+w-1, 1, b+k, ob("cageot_"+tire(L), "east"))
    p.set(a-1, 1, b, ob("tonneau_fort")); p.set(a+w, 1, b, ob("cageot_"+tire(L))); p.set(a+w//2, h-1, b, LAP) if d > 1 else 0; p.set(a, h-1, b-1, LAM+"[facing=north]"); p.set(a+w-1, h-1, b-1, LAM+"[facing=north]")
def parasol(p, a, b):
    """Une table ronde sous un parasol raye."""
    p.box(a, 1, b, a, 4, b, BAR); USED[p.rect(a-3, b-3, a+3, b+3)] = True
    for i in range(-2, 3):
        for k in range(-2, 3):
            r = max(abs(i), abs(k)); m = RU if (i+k) % 2 == 0 else EC
            if abs(i)+abs(k) < 4: p.set(a+i, 5 if r < 2 else 4, b+k, dal(m, r == 2) if r else m)
    for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1)): p.set(a+i, 1, b+k, ob("table_fort")); p.set(a+i*2, 1, b+k*2, ob("tabouret_fort"))
    p.set(a+1, 2, b, LAN)
def tablee(p, a, b, w=2, y=1, bancs=True, ax="x", mets=True):
    """Une table et ses bancs."""
    q = (lambda i, k: (a+i, b+k)) if ax == "x" else (lambda i, k: (a+k, b+i)); fb = "north" if ax == "x" else "east"
    for i in range(w):
        x, z = q(i, 0); p.set(x, y, z, ob("table_carree")); mets and ha(.8) and p.set(x, y+1, z, ob(tire(["repas", "chopes_biere", "bougies", "repas", "chopes_biere"]), tire(NSEW)))
        for k in (-1, 1): x, z = q(i, k); p.libre(x, y, z, ob("banc_fort" if bancs else "tabouret_fort", fb))
def poser_arbre(p, a, b, genre, coul, y=0): x, z = p.at(a, b); planter(genre, x, z, coul, y=p.y+y)
def massif(p, a0, b0, a1, b1, bord=True, L=("fleurs_braise", "fleurs_corail", "touffe_olive_basse", "fleurs_braise", "touffe_or")):
    """Un parterre borde de pierre."""
    q = p.rect(a0, b0, a1, b1); USED[q] = True
    for a in range(a0, a1+1):
        for b in range(b0, b1+1):
            if bord and (a in (a0, a1) or b in (b0, b1)): p.set(a, 1, b, PF if (a in (a0, a1)) and (b in (b0, b1)) or ha(.3) else dal(PF, False) if ha(.5) else PF)
            else: p.set(a, 1, b, "o:herbe_feuilles"); p.set(a, 2, b, "o:"+tire(L))
def solide(p, a0, b0, a1, b1, m="o:pave_feuilles", y=0):
    """Un sol pave a la hauteur du crayon."""
    q = p.rect(a0, b0, a1, b1); e = np.minimum(np.minimum(X[q]-X[q].min(), X[q].max()-X[q]), np.minimum(Z[q]-Z[q].min(), Z[q].max()-Z[q])); g = (e < 1) & (rnd[q] < .72) | (e < 2) & (e >= 1) & (rnd[q] < .38); T[q] = np.where(g, np.where(dp[q] < 3, T[q], pid("o:herbe_feuilles")), np.where(rnd[q] < .8, pid(m), pid("o:pave_automne"))); H[q] = p.y+y; DEMI[q] = False; USED[q] = True; V[q][..., p.y+y+1-Y0:p.y+y+12-Y0] = 0
def vieillir():
    """La pierre prend de la mousse par plaques, plus pres du sol ; le lierre jaune grimpe aux murs de pierre exposes."""
    pf, pfm = pid(PF), pid(PFM); a = np.argwhere(V == pf); h = a[:, 2]-H[a[:, 0], a[:, 1]]; k = noise(a[:, 0]/6.+a[:, 2]/9., a[:, 1]/6.+a[:, 2]/7., 2351)+.8*(RK.random(len(a))-.5); q = k > .34+.02*np.maximum(0, h); a = a[q]; V[a[:, 0], a[:, 1], a[:, 2]] = pfm; print("pierre moussue", len(a))
def lierre(p, a, y, b, f, h, or_=False):
    for k in range(h): p.libre(a, y-k, b, f"o:{('liane_or' if k < h-1 else 'liane_or_bout') if or_ else ('lierre_dore_long' if k < h-1 else 'lierre_dore')}[facing={f}]")
