"""Le quartier du port d'Elyshimasi (la zone test) : les morceaux d'architecture greco-japonais, les batiments, leurs interieurs et la rue.
Chaque batiment se dessine facade au nord (z = 0), sol a y = 0, et se tourne d'un quart de tour par le crayon P."""
from flore import *
from interieurs import *
import interieurs as INT
PC, TT, MA, LIS_, FO, DO = "o:pierre_creme", "o:tuile_turquoise", "o:marbre", "o:calcaire_lisse", "dark_oak_fence", "dark_oak_planks"; COL, SPI = "o:colonne[axis=y]", "o:pierre_spirale"; BIS = "stripped_dark_oak_log[axis=y]"
bis = lambda a: f"stripped_dark_oak_log[axis={a}]"; LA, LP = "lantern[hanging=false]", "lantern[hanging=true]"; PASSAGES = []
# ------------------------------------------------------------------ le terrain
def plat(x0, z0, x1, z1, y, top=PC, under=PC, bord=10, use=True):
    """Une terrasse : le sol a y, le terrain voisin la rejoint en pente."""
    s = (slice(x0-bord-X0, x1+bord+1-X0), slice(z0-bord-Z0, z1+bord+1-Z0)); d = np.maximum(np.maximum(np.maximum(x0-X[s], X[s]-x1), np.maximum(z0-Z[s], Z[s]-z1)), 0); h = H[s]; m = d == 0; t, u = T[s], U[s]
    if bord: g = (d > 0) & ~USED[s] & (S[s] > 4); h[g] = np.clip(h, y-1.2*d, y+1.2*d)[g].astype(np.int16)
    h[m] = y; mats = top if isinstance(top, tuple) else (top,); t[m] = np.array([pid(q) for q in mats])[(rnd[s][m]*len(mats)).astype(int)]; u[m] = pid(under); v = V[s]; v[m, :] = 0; v[m, y+1-Y0:] = 0
    if use: USED[s] |= m
def dessin(x0, z0, x1, z1, plan, **mats):
    """Une mosaique : le plan est repete ; chaque lettre est un bloc."""
    p = plan.split("|")
    for x in range(x0, x1+1):
        for z in range(z0, z1+1):
            e = mats.get(p[(z-z0) % len(p)][(x-x0) % len(p[0])])
            if e: T[x-X0, z-Z0] = pid(e)
def marches(p, w, n, h, m="o:falaise_grise", rampe=True):
    """Un escalier monumental : n blocs vers le fond, il monte de h ; piliers a lanternes et rampes."""
    PASSAGES.append((p.at(w//2, -2), p.y, p.at(w//2, n+1), p.y+h))
    for b in range(n):
        y, y0 = int((b+1)*h/n+1e-6), int(b*h/n+1e-6); p.box(-1, -3, b, w, y, b, PC); p.box(0, y+1, b, w-1, y+7, b, "air")
        for a in range(w): e = PC if a in (0, w-1) else m; p.set(a, y, b, esc(e, "south") if y > y0 else e)
        i, k = p.rect(-1, b, w, b); USED[i, k] = True; H[i, k] = p.y+y; T[i, k] = pid(PC); U[i, k] = pid(PC)
        if rampe:
            for a in (-1, w): p.set(a, y+1, b, "o:pierre_creme"); p.set(a, y+2, b, FO)
    for a in (-1, w):
        for b in {0, n-1}: y = int((b+1)*h/n+1e-6); p.box(a, y+1, b, a, y+2, b, SPI if b else PC); p.set(a, y+3, b, LA)
# ------------------------------------------------------------------ les toits
def toit(p, a0, b0, a1, b1, y, ax="x", n=2, m=TT, mur=PC, av=2, bouts=True):
    """Le toit retrousse : un auvent en dalles dont les coins se relevent, n rangs a quatre pentes, puis un pignon. Rend la hauteur du faite."""
    if av == 2:
        for b in (b0-2, b1+2): p.box(a0-2, y-1, b, a1+2, y-1, b, dal(m)); 
        for a in (a0-2, a1+2): p.box(a, y-1, b0-2, a, y-1, b1+2, dal(m))
        for a in (a0-2, a1+2):
            for b in (b0-2, b1+2):
                p.set(a, y-1, b, m); p.set(a, y, b, "o:tuile_turquoise_dalle[type=bottom]"); p.libre(a, y-2, b, "o:lampe_suspendue[facing=north]") if bouts else None
                for i, k in ((1, 0), (0, 1)): p.set(a+i*(1 if a == a0-2 else -1), y-1, b+k*(1 if b == b0-2 else -1), dal(m, True))
    for b in (b0-1, b1+1): p.box(a0-1, y-1, b, a1+1, y-1, b, dal(m, True))
    for a in (a0-1, a1+1): p.box(a, y-1, b0-1, a, y-1, b1+1, dal(m, True))
    for a in range(a0+1, a1, 3): [p.libre(a, y-2, b, esc(DO, f, True)) for b, f in ((b0-1, "south"), (b1+1, "north"))]   # des consoles sous l'auvent
    for b in range(b0+1, b1, 3): [p.libre(a, y-2, b, esc(DO, f, True)) for a, f in ((a0-1, "east"), (a1+1, "west"))]
    for i in range(n):
        q0, r0, q1, r1 = a0+i, b0+i, a1-i, b1-i
        if q1-q0 < 1 or r1-r0 < 1: break
        p.box(q0, y+i, r0, q1, y+i, r0, esc(m, "south")); p.box(q0, y+i, r1, q1, y+i, r1, esc(m, "north")); p.box(q0, y+i, r0+1, q0, y+i, r1-1, esc(m, "east")); p.box(q1, y+i, r0+1, q1, y+i, r1-1, esc(m, "west"))
    q0, r0, q1, r1 = a0+n, b0+n, a1-n, b1-n; f = p.pignon(q0, r0, q1, r1, y+n, m, ax, 0, mur, 1, m)
    for e in (0, 1):  # la poutre de faite depasse, relevee aux bouts
        a, b = ((q0-1 if e == 0 else q1+1), (r0+r1)//2) if ax == "x" else ((q0+q1)//2, (r0-1 if e == 0 else r1+1)); p.set(a, f+1, b, bis("y")); p.set(a, f+2, b, "o:tuile_turquoise_dalle[type=bottom]")
    return f
def tourelle(p, a0, b0, a1, b1, y, m=TT):
    """Un toit a quatre pentes sur un plan carre, fleche de bois au sommet."""
    for b in (b0-1, b1+1): p.box(a0-1, y-1, b, a1+1, y-1, b, dal(m, True))
    for a in (a0-1, a1+1): p.box(a, y-1, b0-1, a, y-1, b1+1, dal(m, True))
    for a in (a0-1, a1+1):
        for b in (b0-1, b1+1): p.set(a, y, b, dal(m))
    f = p.pyramide(a0, b0, a1, b1, y, m); a, b = (a0+a1)//2, (b0+b1)//2
    while p.get(a, f-1, b) <= 1 and f > y: f -= 1   # la fleche repose sur le faite
    if "_dalle" in PAL[p.get(a, f-1, b)]: p.set(a, f-1, b, m)
    p.set(a, f, b, bis("y")); p.set(a, f+1, b, FO); return f
# ------------------------------------------------------------------ les facades
def baie(p, a, y, b, f="north", w=2, h=3, fleur=True, volets=True):
    """Une fenetre au cintre de pierre, volets et bac de fleurs."""
    dx, dz = D4[f]; q = lambda i: (a+i, b) if dz else (a, b+i); [p.box(*(lambda c: (c[0], y, c[1], c[0], y+h-1, c[1]))(q(i)), f"o:fenetre[facing={f}]") for i in range(w)]
    if w >= 2: lo, hi = (("west", "east") if dz else ("north", "south")); p.set(*(lambda c: (c[0], y+h-1, c[1]))(q(0)), esc(PC, lo, True)); p.set(*(lambda c: (c[0], y+h-1, c[1]))(q(w-1)), esc(PC, hi, True))
    for i in range(w):
        c = q(i); fleur and p.libre(c[0]+dx, y-1, c[1]+dz, f"o:jardiniere_{pick('rose', 'rose', 'violette')}[facing={f}]")
    if volets: [p.libre(q(i)[0]+dx, y+k, q(i)[1]+dz, f"o:volet[facing={f}]") for i in (-1, w) for k in range(h-1)]
def liane(p, a0, a1, y, b, f="north", dens=.55, long=5):
    dx, dz = D4[f]
    for a in range(a0, a1+1):
        if R.random() < dens:
            k = pick("o:glycine_rose", "o:glycine_rose", "o:lierre", "o:lierre_fleuri", "o:glycine_lilas"); c = (a, b) if dz else (b, a)
            for j in range(int(R.integers(1, long))): p.libre(c[0], y-j, c[1], f"{k}[facing={f}]")
def entree(p, a, b=0, w=2, fronton=True):
    """La grande porte a deux battants : colonnes, arc turquoise, fronton de pierre en gradins, lanternes et caisses fleuries ; ou un petit auvent."""
    p.box(a, 1, b, a+w-1, 3, b, "air"); porte(p, a, b, m="dark_oak", double=w == 2); p.box(a, 3, b, a+w-1, 3, b, DO)
    if fronton:
        for q in (a-1, a+w): p.set(q, 1, b-1, SPI); p.box(q, 2, b-1, q, 3, b-1, COL); p.set(q, 4, b-1, "o:frise_turquoise")
        for q in (a-2, a+w+1): p.set(q, 1, b-1, SPI); p.box(q, 2, b-1, q, 3, b-1, PC); p.set(q, 4, b-1, esc(PC, "east" if q < a else "west")); p.libre(q, 3, b-2, m("applique")); p.libre(q, 1, b-2, m("caisse_fleurie"))
        p.set(a, 3, b-1, esc(TT, "west", True)); p.set(a+w-1, 3, b-1, esc(TT, "east", True)); p.box(a, 4, b-1, a+w-1, 4, b-1, TT); p.box(a, 5, b-1, a+w-1, 5, b-1, PC); p.set(a-1, 5, b-1, esc(PC, "east")); p.set(a+w, 5, b-1, esc(PC, "west")); p.box(a, 6, b-1, a+w-1, 6, b-1, dal(PC)); [p.libre(q, 4, b-2, m("lierre_fleuri")) for q in (a-1, a+w)]; p.box(a-2, 0, b-2, a+w+1, 0, b-1, "o:falaise_grise")
    else:
        for q in (a-1, a+w): p.set(q, 1, b-2, SPI); p.set(q, 2, b-2, "o:frise_turquoise"); p.box(q, 3, b-2, q, 3, b-2, BIS); p.set(q, 4, b-1, esc(DO, "south", True)); p.libre(q, 3, b-1, LP); p.libre(q, 1, b-1, m("pot_fleuri"))
        for i, q in enumerate(range(a-2, a+w+2)): p.set(q, 4, b-3, dal(TT)); p.set(q, 4, b-2, dal(TT, True)); p.set(q, 5, b-1, dal(TT))
def batisse(p, w, d, fl, theme, ax="x", porte_a=None, balcon=False, veranda=False, enseigne=None, n=2, dos=True):
    """Un batiment : rez-de-chaussee de pierre creme, etages a pans de bois, frise grecque entre les deux, toit retrousse."""
    e = 5; h = e*fl; p.sol(0, 0, w-1, d-1, None, PC); p.box(-2, 1, -2, w+1, h+9, d+1, "air"); da = porte_a if porte_a is not None else w//2-1
    p.murs(0, 1, 0, w-1, e-1, d-1, PC); p.murs(0, 1, 0, w-1, 1, d-1, "o:falaise_grise"); p.murs(0, e, 0, w-1, e, d-1, "o:frise_grecque" if theme != 3 else PC)
    for k in range(1, fl):
        y = e*k; p.murs(0, y+1, 0, w-1, y+4, d-1, PC); p.murs(0, y+5, 0, w-1, y+5, d-1, "o:frise_turquoise")
        p.box(1, y, 1, w-2, y, d-2, "spruce_planks")
    p.box(1, h, 1, w-2, h, d-2, TT); [p.box(a, h, 1, a, h, d-2, bis("z")) for a in range(3, w-2, 4)]; [p.box(1, h, b, w-2, h, b, bis("x")) for b in (1, d-2)]; p.coins(0, 1, 0, w-1, e-1, d-1, COL); p.coins(0, 1, 0, w-1, 1, d-1, SPI); p.coins(0, e, 0, w-1, e, d-1, SPI); fl > 1 and (p.coins(0, e+1, 0, w-1, h-1, d-1, COL), p.coins(0, h, 0, w-1, h, d-1, SPI))
    for a in range(2, w-3, 4):
        if not (da-3 <= a <= da+3): baie(p, a, 2, 0)
        dos and baie(p, a, 2, d-1, "south")
    for b in range(3, d-3, 4): baie(p, 0, 2, b, "west"); baie(p, w-1, 2, b, "east")
    for k in range(1, fl):
        for a in range(1, w-2, 4): (k == 1 and balcon and abs(a-w//2) < 4) or baie(p, a+(a+1 >= w-1)*-1, e*k+2, 0, h=2, w=2, volets=False); baie(p, a, e*k+2, d-1, "south", h=2, w=2, volets=False)
        for b in range(1, d-2, 4): baie(p, 0, e*k+2, b, "west", h=2, volets=False); baie(p, w-1, e*k+2, b, "east", h=2, volets=False)
    f = toit(p, 0, 0, w-1, d-1, h+1, ax, n); entree(p, da, fronton=theme in (0, 1) or fl == 1 and not veranda)
    if balcon and fl > 1:
        a0, a1 = w//2-3, w//2+3; p.box(a0, e, -2, a1, e, -1, PC); [p.set(a, e-1, -1, esc(PC, "south", True)) for a in (a0, a1)]; p.box(a0, e+1, -2, a1, e+1, -2, FO); [p.set(a, e+1, -1, FO) for a in (a0, a1)]; [(p.set(a, e+1, -2, SPI), p.set(a, e+2, -2, LA)) for a in (a0, a1)]; c = w//2; p.box(c-1, e+1, 0, c, e+3, 0, "air"); [p.box(q, e+1, 0, q, e+3, 0, "o:panneau_coulissant[facing=north]") for q in (c-2, c+1)]; liane(p, a0, a1, e-1, -2, long=3)
    for a in (1, w-3): liane(p, a, a+2, h-1 if fl == 1 else e, -1)
    if enseigne: q = da+3 if da+3 < w-1 else da-3; p.set(q, 4, -1, f"o:enseigne_{enseigne}[facing=north]")
    if veranda: verandah(p, w, da)
    bas = {(a, b) for a in range(1, w-1) for b in range(1, d-1)}; q = p.rect(0, 0, w-1, d-1); V0 = V[q].copy(); st = dict(INT.STATS)
    for essai in range(12):  # chaque maison a sa propre graine ; on recommence si l'escalier ne trouve pas sa place
        R.bit_generator.state = np.random.default_rng(abs(p.x*31+p.z)*100+essai).bit_generator.state; V[q] = V0; INT.STATS.clear(); INT.STATS.update(st); INT.meubler(p, bas, [(e*k, set(bas)) for k in range(1, fl)], ELY, sol="o:dallage_clair", h=e, theme=theme)
        if INT.STATS.get("sans escalier", 0) == st.get("sans escalier", 0): break
    return f
def verandah(p, w, da):
    """Une galerie de bois sur la facade, colonnes et auvent."""
    for a in range(0, w, 4): 
        if not da-2 <= a <= da+3: p.box(a, 1, -3, a, 3, -3, BIS); p.set(a, 4, -3, SPI)
    for a in range(-1, w+1):
        if not da-2 <= a <= da+3: p.set(a, 4, -3, dal(TT)) if p.get(a, 4, -3) <= 1 else None; p.set(a, 4, -4, dal(TT)); p.set(a, 4, -2, dal(TT, True)); p.set(a, 5, -1, dal(TT))
# ------------------------------------------------------------------ les interieurs : cinq themes, turquoise et rose
T_ = "o:tabouret_turquoise"; VC, PF = m("vase_cerisier"), m("pot_fleuri")
def tap(t, w, d, c="turquoise", c2="creme"):
    best = None
    for a, b in t.tout:
        for W_, D_ in ((w, d), (d, w)):
            cs = [(a+i, b+k) for i in range(W_) for k in range(D_)]; n = sum(c_ in t.tout and t.p.get(c_[0], t.y+1, c_[1]) <= 1 for c_ in cs)
            if all(c_ in t.tout for c_ in cs) and n >= .6*len(cs) and (not best or n+R.random() > best[0]): best = (n+R.random(), a, b, W_, D_)
    if best: _, a, b, W_, D_ = best; [t.p.libre(a+i, t.y+1, b+k, m("tapis_"+(c2 if min(i, W_-1-i, k, D_-1-k) == 1 else c))) for i in range(W_) for k in range(D_)]
def tablee(q, n=2, c="turquoise"):
    """Une table garnie et ses chaises des deux cotes."""
    for i in range(n): q.set(i, 1, -1, m("table_nappe", "east")); q.set(i, 2, -1, (VC, m("theiere"), LA)[i % 3]); q.set(i, 1, 0, m("chaise_turquoise")); q.set(i, 1, -2, m("chaise_turquoise", "south"))
def tatami(q):
    q.set(1, 1, -1, m("table_basse_the")); [q.set(a, 1, b, m("coussin")) for a, b in ((0, -1), (2, -1), (1, 0), (1, -2))]
def baldaquin(q):
    """Un grand lit sous un ciel de lit rose."""
    lit(q, 1, 1, -1, "south", "pink"); lit(q, 2, 1, -1, "south", "pink"); [q.set(a, 1, 0, m("chevet")) for a in (0, 3)]; q.set(0, 2, 0, LA); q.set(3, 2, 0, VC); [q.set(a, 3, 0, m("rideau_rose")) for a in (1, 2)]; [q.box(a, 1, -2, a, 3, -2, FO) for a in ()]
def vasques(q, *e): [q.set(i, 1, 0, x) for i, x in enumerate(e)]
def deco_ely(t, n=2): [t.paroi(3, pick("o:tenture_fleur[facing=north]", "o:tenture_fleur_rose[facing=north]", m("bouquet_mural"), m("bouquet_mural"), m("applique"))) for _ in range(n)]; [t.paroi(3, m("applique")) for _ in range(2)]; t.lanternes()
def e_auberge(t):
    t.mur(foyer3, 3, 1, 3); t.mur(comptoir, 4, 1, 1, 4, ("livre_ouvert", None, "vase_cerisier", "chopes")); t.paroi(2, m("porte_cles")); t.mur(cuisine, 4, 1, 3, 4); [t.centre(tablee, 2, 3, 2) for _ in range(3)]; t.mur(tonneaux, 2, 1, 2); t.mur(rayon, 2, 1, 3, 2, ("pots", "pain")); [t.mur(un, 1, 1, 1, PF) for _ in range(2)]; tap(t, 5, 4); deco_ely(t, 3)
def e_boutique(t):
    t.centre(comptoir, 3, 1, 3, ("balance", None, "vase_cerisier")); [t.mur(rayon, 2, 1, 3, 2, k) for k in ("potions", "tissus", ("pots", "colis"), "potions")]; t.mur(chaudron, 2, 1, 2); [t.mur(un, 1, 1, 1, e) for e in (m("caisse_fleurie"), m("panier_osier"), PF, m("amphore"))]; [t.paroi(3, m("herbes"), m("bouquet_mural")) for _ in range(2)]; tap(t, 5, 3); deco_ely(t, 2)
def e_the(t):
    [t.centre(tatami, 3, 3) for _ in range(4)]; t.mur(comptoir, 3, 1, 1, 3, ("theiere", None, "chopes")); t.mur(rayon, 2, 1, 3, 2, "pots"); [t.mur(un, 1, 1, 1, e) for e in (m("vasque_louche"), m("encensoir"), VC, m("fontaine_bambou"))]; t.mur(foyer3, 3, 1, 3); [t.paroi(3, m("voeux")) for _ in range(1)]; tap(t, 6, 4, "rose"); deco_ely(t, 3)
def e_pecheur(t):
    t.mur(cuisine, 3, 1, 3, 3); t.centre(tablee, 2, 3, 2) or t.centre(petite_table, 1, 3); [t.mur(un, 1, 1, 1, e, d) for e, d in ((m("tonneau_ferre"), None), (m("rouleau_corde"), None), (m("caisse_croix"), m("panier_osier")))]; t.paroi(2, m("cannes")); t.paroi(3, m("poissons_suspendus")); t.paroi(3, "o:filet[facing=north]"); t.mur(foyer3, 3, 1, 3); tap(t, 4, 3); deco_ely(t, 1)
def e_logis(t):
    t.mur(foyer3, 3, 1, 3); t.mur(cuisine, 4, 1, 3, 4) or t.mur(cuisine, 3, 1, 3, 3); t.centre(tablee, 3, 3, 3) or t.centre(tablee, 2, 3, 2); t.mur(bibli, 2, 1, 3, 2); t.mur(lecture, 2, 1); [t.mur(un, 1, 1, 1, e) for e in (VC, m("amphore"), PF)]; tap(t, 5, 4, "rose"); deco_ely(t, 2)
def nuit(*plus):
    def f(t):
        t.mur(baldaquin, 4, 2, 3) or t.mur(chambre, 3, 2, 1, "pink", 3) or t.mur(lit1, 1, 2, 1, "pink"); [g(t) for g in plus]; t.mur(armoire, 1, 1, 2); t.mur(bibli, 2, 1, 3, 2); t.mur(commode, 2, 1); t.mur(coffre); t.mur(un, 1, 1, 1, VC); tap(t, 5, 4, "rose"); deco_ely(t, 2)
    return f
LITS = lambda t: [t.mur(chambre, 3, 2, 1, "pink", 3) for _ in range(2)]
ELY = ((e_auberge, nuit(LITS), "chope"), (e_boutique, nuit(), "potion"), (e_the, nuit(lambda t: t.centre(tatami, 3, 3)), "fleur"), (e_pecheur, nuit(), "poisson"), (e_logis, nuit(lambda t: t.mur(secretaire, 2, 2)), None))
# ------------------------------------------------------------------ les petites constructions
def kiosque(p, banc=True, autel=False):
    """Un pavillon de 7 x 7 : socle, quatre colonnes, toit turquoise."""
    p.sol(0, 0, 6, 6, None, PC); p.box(0, 1, 0, 6, 9, 6, "air"); p.box(0, 0, 0, 6, 0, 6, PC); p.box(2, 0, 2, 4, 0, 4, "o:mosaique_turquoise"); p.coins(0, 0, 0, 6, 0, 6, "o:frise_turquoise")
    for a in (0, 6):
        for b in (0, 6): p.set(a, 1, b, SPI); p.box(a, 2, b, a, 4, b, COL)
    p.murs(0, 5, 0, 6, 5, 6, bis("x")); p.box(0, 5, 1, 0, 5, 5, bis("z")); p.box(6, 5, 1, 6, 5, 5, bis("z")); p.box(1, 5, 1, 5, 5, 5, DO); tourelle(p, 0, 0, 6, 6, 6); p.set(3, 4, 3, m("lampe_suspendue"))
    for s in ((0, "west"), (6, "east")): [p.set(s[0], 1, b, FO) for b in (1, 5)]; banc and [p.set(s[0], 1, b, m("banc_pierre", "east" if s[0] == 0 else "west")) for b in (2, 3, 4)]
    if autel: p.set(3, 1, 5, m("autel")); [p.set(a, 1, 5, m("brasero")) for a in (1, 5)]
    [p.libre(a, 1, -1, m("caisse_fleurie")) for a in (0, 6)]; liane(p, 0, 6, 5, -1, long=4, dens=.6)
def fontaine_ely(p):
    """Une fontaine a deux vasques, dans un bassin a pans coupes ; le milieu est a 0, 0."""
    for a in range(-4, 5):
        for b in range(-4, 5):
            k = abs(a)+abs(b)
            if k <= 6: r = k == 6 or max(abs(a), abs(b)) == 4; p.set(a, 0, b, "o:mosaique_turquoise"); p.set(a, 1, b, PC if r else 2 and "water")
    for a, b in ((4, 0), (-4, 0), (0, 4), (0, -4)): p.set(a, 1, b, "o:frise_turquoise"); 
    for a, b in ((3, 3), (-3, 3), (3, -3), (-3, -3)): p.set(a, 1, b, SPI); p.set(a, 2, b, LA)
    p.box(0, 1, 0, 0, 5, 0, COL); 
    for a in range(-1, 2):
        for b in range(-1, 2): p.set(a, 3, b, PC if (a, b) != (0, 0) else COL); (a, b) != (0, 0) and p.set(a, 4, b, "water" if a*b == 0 else dal(PC))
    p.set(0, 5, 0, MA); p.set(0, 6, 0, "water"); [p.set(a, y, b, "water[level=8]") for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) for y in (5, 6)]; [p.set(2*a, y, 2*b, "water[level=8]") for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) for y in (2, 3, 4)]
def lampadaire(p, double=False, f="north"):
    p.set(0, 1, 0, SPI); p.set(0, 2, 0, "o:tuile_turquoise_dalle[type=bottom]"); p.box(0, 2, 0, 0, 4, 0, FO); p.set(0, 5, 0, bis("y"))
    for s in ((1, -1) if double else (1,)): p.set(s, 5, 0, FO); p.set(s, 4, 0, LP)
def toro(p, a, b, y=1, f="north"): p.set(a, y, b, m("lanterne_pierre", f)); p.set(a, y+1, b, m("lanterne_pierre_haut", f))
def etal_ely(p, c="turquoise", biens=()):
    """Un etal de 5 x 3 a la toile rayee."""
    p.coins(0, 1, 0, 4, 3, 2, FO)
    for a in range(-1, 6): t = "o:toile_"+(c if a % 2 else "blanche"); p.set(a, 3, -1, dal(t, True)); p.set(a, 4, 0, dal(t)); p.set(a, 4, 1, dal(t, True)); p.set(a, 4, 2, dal(t))
    for a in range(5): p.set(a, 1, 0, biens[a % len(biens)]); 
    p.set(1, 3, 1, LP); p.set(3, 3, 1, LP); p.set(0, 1, 2, m("tonneau_ferre")); p.set(4, 1, 2, m("caisse_croix"))
def pont_ely(p, L=11, w=3):
    """Un pont en arc : L blocs de long (z), w de large."""
    PASSAGES.append((p.at(w//2, -2), p.y, p.at(w//2, L+1), p.y))
    for b in range(L):
        k = min(b, L-1-b); h = min(k+1, 3) if k < 3 else 3; f = "south" if b < L/2 else "north"
        for a in range(w): p.set(a, h, b, esc(PC, f) if k < 3 else PC); k >= 1 and p.set(a, h-1, b, PC if k < 3 else dal(PC, True)); k < 1 and p.set(a, 0, b, PC)
        for a in (-1, w): p.set(a, h, b, "o:frise_turquoise" if b % 2 else PC); p.set(a, h+1, b, FO); k == 0 and (p.set(a, h+1, b, SPI), p.set(a, h+2, b, LA)); b == L//2 and (p.set(a, h+1, b, SPI), p.set(a, h+2, b, LA))
def pergola_ely(p, n=9):
    """Une treille de glycine, n blocs de long."""
    for a in range(0, n, 4):
        for b in (0, 4): p.set(a, 1, b, SPI); p.box(a, 2, b, a, 4, b, COL)
        p.box(a, 5, -1, a, 5, 5, bis("z"))
    for b in (0, 4): p.box(-1, 5, b, n, 5, b, bis("x"))
    for a in range(-1, n+1):
        for b in range(-1, 6):
            if p.get(a, 5, b) <= 1 and R.random() < .55: p.set(a, 5, b, "oak_leaves[persistent=true]")
            if R.random() < .5: R.random() < .8 and p.libre(a, 4, b, m("grappes_"+pick("rose", "lilas", "lilas"), pick(*NSEW)))
    [p.libre(a, 1, 4, m("banc_pierre")) for a in range(1, n-1) if a % 4]
def grue(p):
    """La grue du quai : socle de pierre, mat, bras incline et caisse suspendue."""
    p.box(-1, 1, -1, 1, 2, 1, PC); p.coins(-1, 2, -1, 1, 2, 1, "o:tuile_turquoise_dalle[type=bottom]"); p.box(0, 3, 0, 0, 8, 0, BIS); p.set(0, 9, 0, "o:tuile_turquoise_dalle[type=bottom]"); [p.set(0, 7+i//2, -1-i, bis("z")) for i in range(6)]; [p.set(0, 5+i, -1-i, FO) for i in range(2)]; p.set(0, 5, 1, "barrel[facing=east]")
    for y in (6, 7, 8): p.set(0, y, -6, "chain[axis=y]")
    p.set(0, 9, -6, bis("z")); p.set(0, 5, -6, m("caisse_croix"))
def temple(p, w=23, d=17):
    """Le temple : un peristyle de colonnes, deux toits l'un sur l'autre, une nef, la statue et ses braseros."""
    p.sol(-1, -1, w, d, None, PC); p.box(-3, 1, -3, w+2, 22, d+2, "air"); p.box(-1, 0, -1, w, 0, d, "o:pave_clair"); p.murs(-1, 0, -1, w, 0, d, "o:frise_turquoise")
    for a in range(0, w, 1):
        for b in (0, d-1):
            if a % 3 == 1 or a in (0, w-1): p.set(a, 1, b, SPI); p.box(a, 2, b, a, 6, b, COL); p.set(a, 7, b, SPI)
    for b in range(0, d, 4):
        for a in (0, w-1): p.set(a, 1, b, SPI); p.box(a, 2, b, a, 6, b, COL); p.set(a, 7, b, SPI)
    c = w//2; p.box(c-2, 1, 0, c+2, 7, 0, "air"); [(p.set(q, 1, 0, SPI), p.box(q, 2, 0, q, 6, 0, COL), p.set(q, 7, 0, SPI)) for q in (c-3, c+3)]
    p.murs(0, 8, 0, w-1, 8, d-1, "o:frise_grecque"); p.box(1, 8, 1, w-2, 8, d-2, DO); p.murs(3, 1, 3, w-4, 7, d-3, PC); p.murs(3, 1, 3, w-4, 1, d-3, "o:falaise_grise"); p.murs(3, 7, 3, w-4, 7, d-3, "o:frise_turquoise"); p.box(4, 0, 4, w-5, 0, d-4, "o:dallage_clair"); p.coins(3, 1, 3, w-4, 6, d-3, COL)
    p.box(c-1, 1, 3, c+1, 5, 3, "air"); p.set(c-1, 5, 3, esc(PC, "west", True)); p.set(c+1, 5, 3, esc(PC, "east", True)); [p.box(q, 1, 3, q, 4, 3, "o:panneau_coulissant[facing=north]") for q in ()]
    for a in (5, w-7): baie(p, a, 2, 3, h=4, volets=False)
    for b in range(5, d-5, 4): baie(p, 3, 2, b, "west", h=4, volets=False); baie(p, w-4, 2, b, "east", h=4, volets=False)
    # le toit du bas, puis la lanterne et son toit
    y = 9
    for i in range(4): p.box(i, y+i, i, w-1-i, y+i, i, esc(TT, "south")); p.box(i, y+i, d-1-i, w-1-i, y+i, d-1-i, esc(TT, "north")); p.box(i, y+i, i+1, i, y+i, d-2-i, esc(TT, "east")); p.box(w-1-i, y+i, i+1, w-1-i, y+i, d-2-i, esc(TT, "west"))
    for b in (-1, d): p.box(-1, 8, b, w, 8, b, dal(TT, True))
    for a in (-1, w): p.box(a, 8, -1, a, 8, d, dal(TT, True)); [p.set(a, 9, b, dal(TT)) for b in (-1, d)]; [p.libre(a, 7, b, m("lampe_suspendue")) for b in (-1, d)]
    p.box(4, 8, 4, w-5, 12, d-5, "air"); p.murs(4, 9, 4, w-5, 15, d-5, PC); p.murs(4, 8, 4, w-5, 8, d-5, bis("x")); p.murs(4, 15, 4, w-5, 15, d-5, "o:frise_turquoise"); p.box(5, 9, 5, w-6, 16, d-6, "air"); p.coins(4, 13, 4, w-5, 15, d-5, BIS)
    for a in range(6, w-6, 3): [p.box(a, 13, b, a, 14, b, f"o:fenetre[facing={f}]") for b, f in ((4, "north"), (d-5, "south"))]
    toit(p, 4, 4, w-5, d-5, 16, "x", 2); fr = p.pignon(c-4, -1, c+4, 5, 9, TT, "z", 1, PC, 0); p.box(c-1, 10, -1, c+1, 11, -1, "o:mosaique_rose")
    # la nef
    for a in (6, w-7): [(p.set(a, 1, b, SPI), p.box(a, 2, b, a, 7, b, COL), p.set(a, 8, b, bis("y"))) for b in (6, 10)]; [p.box(a, 1, b, a, 1, b, m("banc_pierre", "south")) for b in ()]
    for b in range(4, d-5): [p.set(a, 1, b, m("tapis_"+("creme" if abs(a-c) == 1 else "turquoise"))) for a in (c-1, c, c+1)]
    p.box(c-3, 1, d-5, c+3, 1, d-4, PC); p.box(c-1, 1, d-6, c+1, 1, d-6, esc(PC, "south")); p.box(c-1, 2, d-4, c+1, 2, d-4, MA); p.set(c, 3, d-4, m("grande_statue")); [p.set(a, 2, d-4, m("grand_brasero")) for a in (c-3, c+3)]; [p.set(a, 2, d-5, e) for a, e in ((c-2, m("vase_cerisier")), (c+2, m("amphore")))]
    for a in (4, w-5): p.set(a, 1, 4, m("encensoir")); p.set(a, 1, d-5 if 0 else 11, m("vasque_louche", "east" if a == 4 else "west")); [p.set(a, 1, b, m("banc_pierre", "east" if a == 4 else "west")) for b in (7, 8, 9)]
    for a in (c-4, c+4): p.set(a, 6, d-4, m("tenture_fleur"))
    p.box(c, 12, 8, c, 15, 8, "chain[axis=y]"); p.set(c, 11, 8, m("grand_lustre")); [p.pend(a, 7, 8, 1) for a in ()]
    [p.set(a, 7, 1, m("lampe_suspendue")) for a in (c-5, c+5)]; [p.set(c+a, 7, 0, m("corde_sacree")) for a in (-1, 0, 1)]; [toro(p, c+a, -3) for a in (-5, 5)]; [p.libre(a, 1, -2, m("caisse_fleurie")) for a in (2, w-3)]
# ------------------------------------------------------------------ les douze petites structures
def socle(p, w, d, h=9, marches_=3):
    """Le socle de pierre creme : un rang au sol, un rang en retrait, des cubes turquoise aux coins, des marches devant. On marche a y = 2."""
    p.sol(-1, -1, w, d, None, PC); p.box(-1, 1, -1, w, h, d, "air"); p.murs(-1, 0, -1, w, 0, d, PC); p.box(0, 1, 0, w-1, 1, d-1, PC); p.coins(-1, 1, -1, w, 1, d, TT); p.coins(0, 1, 0, w-1, 1, d-1, TT)
    c = w//2; k = marches_//2; p.box(c-k, 1, -1, c+k, 1, -1, esc(PC, "south")); q = p.rect(c-k, -2, c+k, -2); USED[q] = True
def toiture(p, a0, b0, a1, b1, y, coin=None, n=9):
    """Le toit des pavillons : une poutre brune, puis des gradins turquoise jusqu'au bout de bois."""
    for b in (b0, b1): p.box(a0, y-1, b, a1, y-1, b, bis("x"))
    for a in (a0, a1): p.box(a, y-1, b0, a, y-1, b1, bis("z"))
    for a in range(a0-1, a1+2): [p.libre(a, y-1, b, esc(DO, f, True)) for b, f in ((b0-1, "south"), (b1+1, "north")) if (a-a0) % 2 == 0]
    for b in range(b0, b1+1): [p.libre(a, y-1, b, esc(DO, f, True)) for a, f in ((a0-1, "east"), (a1+1, "west")) if (b-b0) % 2 == 0]
    q0, r0, q1, r1 = a0-1, b0-1, a1+1, b1+1; p.box(q0, y, r0, q1, y, r1, TT); [p.set(a, y, b, coin or TT) for a in (q0-0, q1) for b in (r0, r1)]
    for a in range(q0-1, q1+2): [p.libre(a, y, b, dal(TT)) for b in (r0-1, r1+1) if q0 <= a <= q1]
    for b in range(r0, r1+1): [p.libre(a, y, b, dal(TT)) for a in (q0-1, q1+1)]
    if coin: [p.set(a, y+1, b, "o:pierre_creme_dalle[type=bottom]") for a in (q0, q1) for b in (r0, r1)]
    q0 += 1; r0 += 1; q1 -= 1; r1 -= 1; y += 1; f = p.pyramide(q0, r0, q1, r1, y, TT); a, b = (a0+a1)//2, (b0+b1)//2; p.set(a, f-1, b, TT); p.set(a, f, b, bis("y")); p.set(a, f+1, b, dal(DO)); return f
def s_sanctuaire(p):
    socle(p, 5, 5); [p.set(a, 2, b, PC) or p.box(a, 3, b, a, 5, b, BIS) for a in (0, 4) for b in (0, 4)]; toiture(p, 0, 0, 4, 4, 7, PC); p.set(2, 2, 3, m("autel")); p.set(2, 5, 1, "chain[axis=y]"); p.set(2, 4, 1, LP); [p.libre(a, 1, -1, m("pot_fleuri")) for a in (0, 4)]
def s_puits(p):
    socle(p, 5, 5); p.box(1, 1, 1, 3, 2, 3, PC); p.box(2, -4, 2, 2, 2, 2, "water"); p.box(2, 2, 2, 2, 2, 2, "air"); p.box(2, 1, 2, 2, 1, 2, "water"); [p.set(a, 2, b, PC) for a, b in ((1, 1), (3, 1), (1, 3), (3, 3))]; [p.box(a, 2, 2, a, 5, 2, BIS) for a in (0, 4)]; [p.set(a, 2, b, esc(PC, f)) for a, b, f in ((2, 1, "south"), (2, 3, "north"))]
    [p.set(a, 5, 2, m("corde_puits")) for a in (1, 2, 3)]; p.set(2, 4, 2, m("seau_puits")); [p.box(a, 2, b, a, 5, b, BIS) for a in (0, 4) for b in (0, 4)]; toiture(p, 0, 0, 4, 4, 7); [p.libre(a, 6, 0, LP) for a in ()]; [p.libre(a, 6, -1, LP) for a in (-1, 5)]; liane(p, 3, 4, 5, -1, long=4)
def s_portique(p):
    """Le portique : deux piliers aux bannieres roses, une double poutre et un toit turquoise releve. Neuf de large."""
    p.box(-1, 1, -1, 9, 9, 3, "air"); p.sol(-1, -1, 9, 3, None, PC); PASSAGES.append((p.at(4, -3), p.y, p.at(4, 5), p.y))
    for a in (1, 7): p.box(a-1, 1, 0, a+1, 1, 2, PC); p.coins(a-1, 1, 0, a+1, 1, 2, TT); p.box(a, 2, 1, a, 5, 1, PC); p.set(a, 6, 1, BIS); p.set(a, 4, 0, m("tenture_fleur_rose")); p.libre(a+(1 if a > 4 else -1), 5, 1, LP); p.libre(a, 1, -1, m("caisse_fleurie"))
    p.box(0, 6, 1, 8, 6, 1, bis("x")); p.box(2, 7, 1, 6, 7, 1, FO); p.box(-1, 8, 1, 9, 8, 1, bis("x"))
    for a in range(-1, 10): p.set(a, 9 if a in (-1, 0, 8, 9) else 8, 0, dal(TT, a not in (-1, 0, 8, 9))); p.set(a, 9 if a in (-1, 0, 8, 9) else 8, 2, dal(TT, a not in (-1, 0, 8, 9))); p.set(a, 9, 1, TT)
    [p.set(a, 10, 1, bis("y")) for a in (-1, 9)]
def s_etal(p, biens=("presentoir_pomme", "plateau_pain", None)):
    socle(p, 7, 5, marches_=3); [p.box(a, 2, b, a, 5, b, BIS) for a in (0, 6) for b in (0, 4)]; p.box(0, 6, 4, 6, 6, 4, bis("x")); p.box(-1, 6, 3, 7, 6, 4, TT); p.box(-1, 7, 4, 7, 7, 4, dal(TT)); [p.set(a, 7, 4, bis("y")) for a in (0, 6)]
    for a in range(-1, 8): t = "o:toile_"+("rose" if a % 2 else "blanche"); p.set(a, 6, 2, dal(t)); p.set(a, 5, 1, dal(t, True)); p.set(a, 5, 0, dal(t)) if a not in (0, 6) else p.set(a, 5, 0, dal(t)); p.set(a, 4, -1, dal(t, True))
    for a in range(1, 6): p.set(a, 2, 1, m("comptoir")) if a != 5 else None
    [p.set(a, 3, 1, m(e)) for a, e in ((1, "caisse_fleurie"), (3, "coupe_fruits"), (4, "plateau_pain"))]; p.box(1, 2, 4, 5, 3, 4, FO); p.set(2, 5, 3, LP); [p.libre(a, 2, 0, m("caisse_fleurie")) for a in (1, 6)]; p.set(6, 2, 2, m("tonneau_ferre")); liane(p, 5, 6, 5, -1, long=3)
def s_gloriette(p):
    """La gloriette : colonnes claires reliees par des arcs, bacs de fleurs, mosaique au sol."""
    socle(p, 7, 7, 11); [p.box(a, 2, b, a, 4, b, COL) or p.set(a, 5, b, SPI) for a in (0, 6) for b in (0, 6)]; p.box(2, 1, 2, 4, 1, 4, "o:mosaique_turquoise"); p.murs(0, 6, 0, 6, 6, 6, PC)
    for b in (0, 6): p.set(1, 5, b, esc(PC, "west", True)); p.set(5, 5, b, esc(PC, "east", True))
    for a in (0, 6): p.set(a, 5, 1, esc(PC, "north", True)); p.set(a, 5, 5, esc(PC, "south", True)); p.box(a, 2, 1, a, 2, 5, FO)
    p.box(1, 2, 6, 5, 2, 6, FO); toiture(p, 0, 0, 6, 6, 8); p.murs(0, 7, 0, 6, 7, 6, bis("x")); p.set(3, 6, 3, LP); p.set(3, 7, 3, DO); [p.libre(a, 1, -1, m("caisse_fleurie")) for a in (0, 6)]; [liane(p, a, a+1, 5, -1, long=4, dens=.9) for a in (0, 5)]
def s_abri(p):
    """L'abri aux deux bancs, sous un toit a deux pentes."""
    socle(p, 9, 5, 10); [p.box(a, 2, b, a, 4, b, PC) or p.set(a, 2, b, TT) or p.set(a, 5, b, BIS) for a in (0, 8) for b in (0, 4)]; p.box(3, 1, 1, 5, 1, 3, "o:mosaique_turquoise"); [p.box(a, 6, 0, a, 6, 4, PC) for a in (0, 8)]; [p.box(0, 6, b, 8, 6, b, bis("x")) for b in (0, 4)]; p.pignon(0, 0, 8, 4, 7, TT, "x", 1, PC, 1); [p.box(a, 9, 2, a, 11, 2, bis("y")) for a in (-1, 9)]
    p.box(1, 2, 4, 7, 3, 4, FO); [p.set(a, 2, 3, m("banc_pierre")) for a in (1, 2, 3, 5, 6, 7)]; p.set(4, 6, 2, bis("x")); p.set(4, 5, 2, LP); [p.libre(a, 1, -1, m("caisse_fleurie")) for a in (0, 1)]; liane(p, 0, 2, 5, -1, long=4); liane(p, 7, 8, 5, -1, long=4)
def s_garde(p):
    """Le poste de garde : une petite piece de bois et de pierre, une banniere rose au toit."""
    socle(p, 7, 7, 12); p.murs(1, 2, 1, 5, 4, 5, DO); p.coins(1, 2, 1, 5, 5, 5, BIS); p.murs(1, 2, 1, 5, 2, 5, PC); p.box(2, 2, 2, 4, 4, 4, "air"); p.box(3, 2, 1, 3, 3, 1, "air"); porte(p, 3, 1, 2, "dark_oak"); [p.set(a, 3, 1, "o:fenetre[facing=north]") for a in (2, 4)]; [p.set(a, 3, 3, f"o:fenetre[facing={f}]") for a, f in ((1, "west"), (5, "east"))]
    p.set(2, 2, 4, m("bureau")); p.set(2, 3, 4, LA); p.set(4, 2, 4, "chest[facing=north,type=single]"); p.set(4, 2, 3, T_); p.set(3, 4, 4, m("tenture_fleur")); p.box(2, 5, 2, 4, 5, 4, DO); toiture(p, 1, 1, 5, 5, 6)
    for a, b in ((0, 0), (6, 0), (0, 6), (6, 6)): p.set(a, 2, b, PC); p.set(a, 3, b, dal(PC))
    p.box(0, 2, 1, 0, 2, 5, FO); p.box(6, 2, 1, 6, 2, 5, FO); p.box(6, 2, 0, 6, 5, 0, BIS); p.set(6, 6, 0, bis("x")); p.set(7, 6, 0, bis("x")); p.set(7, 5, 0, LP); [p.libre(a, 1, -1, m("caisse_fleurie")) for a in (0, 5)]
def s_tour(p):
    """La tour de garde : un fut creme aux bannieres roses, une plateforme de bois sous le toit ; une echelle dedans."""
    socle(p, 7, 7, 19); p.box(1, 2, 1, 5, 9, 5, PC); p.box(2, 2, 2, 4, 9, 4, "air"); p.box(3, 2, 1, 3, 3, 1, "air"); p.set(3, 4, 1, SPI); p.box(0, 10, 0, 6, 10, 6, PC); p.murs(0, 9, 0, 6, 9, 6, esc(PC, "south", True)); [p.box(q, 9, 1, q, 9, 5, esc(PC, f, True)) for q, f in ((0, "east"), (6, "west"))]; p.box(1, 9, 6, 5, 9, 6, esc(PC, "north", True)); p.box(1, 9, 1, 5, 9, 5, PC); p.box(2, 9, 2, 4, 9, 4, "air")
    p.set(3, 10, 4, "air"); [p.set(3, y, 4, "ladder[facing=north]") for y in range(2, 11)]; p.murs(0, 11, 0, 6, 11, 6, FO); [p.box(a, 11, b, a, 14, b, BIS) for a in (1, 5) for b in (1, 5)]; toiture(p, 1, 1, 5, 5, 16); [p.set(a, 14, 0, LP) for a in ()]; [p.libre(a, 15, b, LP) for a in (0, 6) for b in (0, 6)]; [p.set(a, 8, 0, m("tenture_fleur_rose")) for a in (1, 5)]; liane(p, 2, 4, 8, 0, long=6, dens=.8); [p.libre(a, 1, -1, m("caisse_fleurie")) for a in (0, 6)]; p.set(2, 2, 2, m("tonneau_ferre")); p.set(4, 5, 2, LA) if 0 else p.set(2, 5, 3, m("applique", "east"))
def s_the(p):
    """Le pavillon de the : table basse, coussins, voiles brodes."""
    socle(p, 9, 7, 11); [p.box(a, 2, b, a, 5, b, BIS) for a in (0, 8) for b in (0, 6)]; [p.set(a, 2, b, PC) for a in (2, 6) for b in (0,)]; [p.box(a, 2, 0, a, 2, 0, FO) for a in (1, 7)]; p.box(1, 2, 6, 7, 2, 6, FO); [p.box(a, 2, 1, a, 2, 5, FO) for a in (0, 8)]; toiture(p, 0, 0, 8, 6, 7)
    p.set(4, 2, 3, m("table_basse_the")); p.set(5, 2, 3, m("table_basse_the")); p.set(3, 2, 3, m("table_basse")) if 0 else None; [p.set(a, 2, b, m("coussin_rose")) for a, b in ((4, 2), (5, 4), (3, 3), (6, 3), (4, 4), (5, 2))]; [p.set(a, 5, 0, m("voile_fleuri")) for a in (1, 3, 5, 7)]; [p.libre(a, 6, b, LP) for a in (-1, 9) for b in (-1, 7)]; p.set(4, 6, 3, LP); [p.libre(a, 1, -1, m("caisse_fleurie")) for a in (0, 7)]; p.set(1, 2, 1, VC); p.set(4, 6, 3, bis("x")); p.set(4, 5, 3, LP)
def s_fontaine(p):
    """La fontaine murale : un arc de pierre en gradins, l'eau tombe d'un carre turquoise dans un bassin a lotus. Neuf de large, le mur au fond."""
    p.sol(-1, -1, 9, 7, None, PC); p.box(-1, 1, -1, 9, 11, 6, "air"); p.box(0, 0, 0, 8, 0, 6, "o:mosaique_turquoise"); p.box(0, 1, 6, 8, 7, 6, "o:falaise_moussue"); p.murs(0, 1, 0, 8, 1, 6, PC); p.coins(0, 1, 0, 8, 1, 6, TT); p.box(1, 1, 1, 7, 1, 5, "water"); p.box(3, 1, 0, 5, 1, 0, "o:frise_turquoise"); [p.set(a, 1, 0, dal(PC)) for a in (2, 6)] if 0 else None
    for a in (1, 7): p.box(a, 1, 5, a, 6, 5, PC); p.set(a, 1, 5, SPI); p.set(a, 2, 4, SPI) if 0 else None; p.box(a+(1 if a > 4 else -1), 1, 5, a+(1 if a > 4 else -1), 4, 5, PC); p.set(a+(1 if a > 4 else -1), 5, 5, dal(TT)); p.set(a, 4, 4, LP); p.set(a, 5, 4, bis("z"))
    p.set(2, 6, 5, esc(PC, "west", True)); p.set(6, 6, 5, esc(PC, "east", True)); p.box(1, 7, 5, 7, 7, 5, PC); p.box(2, 8, 5, 6, 8, 5, PC); p.set(1, 8, 5, TT); p.set(7, 8, 5, TT); p.box(3, 9, 5, 5, 9, 5, TT); p.set(4, 10, 5, dal(TT)); p.box(3, 5, 6, 5, 7, 6, TT); p.set(4, 5, 5, PC) if 0 else None
    p.set(4, 5, 5, "water"); p.box(3, 5, 6, 5, 5, 6, TT); p.box(4, 2, 5, 4, 4, 5, "water[level=8]"); [p.set(a, 2, b, m("lotus", f)) for a, b, f in ((2, 2, "north"), (6, 3, "east"))]; p.set(3, 2, 1, "lily_pad"); [p.libre(a, 1, -1, m("caisse_fleurie")) for a in (0, 8)]; [p.libre(a, 6-j, 4, m("glycine_rose")) for a in (6, 7, 8, 0) for j in range(int(R.integers(1, 4)))]; [p.set(a, 2, 0, LA) for a in (0, 8)]
def s_cabane(p):
    """La cabane du pecheur : une piece de pierre et de bois, un ponton sur pilotis. Facade vers l'eau. 11 x 9, plus 6 de ponton."""
    w, d = 11, 8; p.sol(0, 0, w-1, d-1, None, PC); p.box(-2, 1, -6, w+1, 12, d+1, "air"); p.murs(0, 1, 0, w-1, 4, d-1, PC); p.coins(0, 1, 0, w-1, 4, d-1, BIS); p.box(0, 0, 0, w-1, 0, d-1, "spruce_planks"); p.murs(0, 5, 0, w-1, 5, d-1, bis("x")); [p.box(a, 5, 1, a, 5, d-2, bis("z")) for a in (0, w-1)]; p.box(1, 1, 1, w-2, 5, d-2, "air")
    p.box(5, 1, 0, 5, 2, 0, "air"); porte(p, 5, 0, 1, "spruce"); p.box(5, 1, d-1, 5, 2, d-1, "air"); porte(p, 5, d-1, 1, "spruce", "north"); [p.box(a, 1, 0, a, 3, 0, DO) for a in (4, 6)]; [p.box(a, 2, 0, a, 3, 0, "o:fenetre[facing=north]") for a in (7, 8)]; p.box(2, 2, 0, 2, 3, 0, "o:fenetre[facing=north]"); p.set(2, 3, -1, "o:filet[facing=north]"); p.box(0, 2, 3, 0, 3, 4, "o:fenetre[facing=west]"); p.box(w-1, 2, 3, w-1, 3, 4, "o:fenetre[facing=east]")
    p.pignon(0, 0, w-1, d-1, 5, TT, "x", 1, PC, 1); [p.set(a, 10, d//2, bis("y")) for a in (-1, w)]; cheminee(p, w-3, d-2, 5, 10, PC, True); [p.set(a, 4, -2, dal(TT)) for a in range(-1, w+1)]; [p.set(a, 4, -1, dal(TT, True)) for a in range(-1, w+1)]; [p.box(a, 1, -2, a, 3, -2, BIS) for a in (0, w-1)]
    for a in range(-1, w+1):
        for b in range(-6, 0): p.set(a, 0, b, "spruce_planks")
    for a in (-1, 4, w):
        for b in (-6, -2): x, z = p.at(a, b); g = int(H[x-X0, z-Z0]); V[x-X0, z-Z0, g+1-Y0:p.y-Y0] = pid("dark_oak_log[axis=y]"); p.set(a, 1, b, "dark_oak_log[axis=y]"); b == -6 and p.set(a, 2, b, LA)
    [p.libre(a, 1, -6, FO) for a in range(-1, w+1) if a not in (6, 7, 8)]; [p.libre(q, 1, b, FO) for q in (-1, w) for b in range(-6, 0) if (q, b) != (-1, -1)]; [p.libre(a, 1, -1, m(e)) for a, e in ((0, "tonneau_ferre"), (1, "caisse_fleurie"), (3, "cannes_tonneau"), (9, "caisse_croix"), (10, "rouleau_corde"))]
    INT.meubler(p, {(a, b) for a in range(1, w-1) for b in range(1, d-1)}, [], ELY, sol="spruce_planks", h=5, theme=3)
# ------------------------------------------------------------------ le port
def potence(p, x, z, f):
    """Le lampadaire des quais : mat brun, tete turquoise, lanterne au bout du bras."""
    q = P(x, int(H[x-X0, z-Z0]), z)
    if all(q.get(0, k, 0) <= 1 for k in (1, 2, 3, 4)): q.set(0, 1, 0, SPI); q.set(0, 2, 0, m("lampadaire_potence", f)); q.set(0, 3, 0, m("lampadaire_potence", f)); q.set(0, 4, 0, m("lampadaire_bras", f))
def grue_port(p):
    """La grue : socle de pierre aux coins turquoise, tour de bois, bras incline et sa caisse. Bras vers le nord du crayon."""
    p.box(-2, 1, -2, 2, 11, 2, "air"); p.box(-2, 1, -2, 2, 1, 2, "o:falaise_grise"); p.coins(-2, 1, -2, 2, 2, 2, PC); p.coins(-2, 3, -2, 2, 3, 2, dal(TT)); p.box(-1, 2, -1, 1, 3, 1, PC); p.murs(-1, 4, -1, 1, 4, 1, TT); p.set(0, 4, 0, TT); p.box(0, 5, 0, 0, 9, 0, BIS); p.box(0, 5, 1, 0, 8, 1, BIS); p.set(0, 10, 0, dal(TT)); p.set(0, 9, 1, dal(TT)); p.set(-2, 2, 0, m("treuil", "west"))
    for i in range(7): p.set(0, 7+i//2, -1-i, esc(DO, "north") if i % 2 else DO); i % 2 == 0 and p.set(0, 6+i//2, -1-i, esc(DO, "south", True)); i < 6 and p.set(0, 8+(i+1)//2, -1-i, FO)
    [p.set(0, y, -7, "chain[axis=y]") for y in (9, 8, 7, 6)]; p.set(0, 5, -7, m("corde_sacree")) if 0 else p.set(0, 5, -7, "chain[axis=y]"); p.set(0, 4, -7, m("caisse_croix")); p.set(0, 10, -7, DO); p.set(1, 7, 0, bis("x")); p.set(1, 6, 0, LP)
def echoppe(p, genre="peche"):
    """Un comptoir de quai, 7 x 4. peche : toit turquoise a fanions creme ; poisson : toile creme et bannieres turquoise."""
    p.box(-1, 1, -1, 7, 7, 4, "air"); [p.box(a, 1, b, a, 4, b, BIS) for a in (0, 6) for b in (0, 3)]; [p.set(a, 1, 0, PC) for a in (0, 6)]; p.box(-1, 5, 0, 7, 5, 0, bis("x")); p.box(-1, 5, 3, 7, 5, 3, bis("x")); [p.set(a, 5, b, bis("z")) for a in (0, 6) for b in (1, 2)]; [p.set(a, 4, -1, LP) if 0 else p.libre(a, 4, 1, LP) for a in (1, 5)]
    if genre == "peche":
        for a in range(-1, 8): p.set(a, 5, -1, TT); p.set(a, 6, 0, esc(TT, "south")); p.set(a, 6, 1, TT); p.set(a, 6, 2, TT); p.set(a, 6, 3, esc(TT, "north")); a % 2 == 0 and p.set(a, 4, -1, m("fanion_creme"))
        p.box(1, 1, 3, 5, 4, 3, DO); p.box(4, 2, 3, 5, 4, 3, "o:filet_sec[facing=north]") if 0 else None; [p.set(a, y, 2, m(e)) for a, y, e in ((1, 1, "etagere_colis"), (1, 2, "etagere_pots"), (2, 1, "etagere_colis"), (2, 2, "etagere_colis"), (2, 3, "cannes"))]; [p.set(a, 1, 0, m("table_basse")) if 0 else p.set(a, 1, 0, "o:table_bois") for a in (2, 3)]; p.set(4, 1, 0, "o:table_bois"); p.set(4, 2, 0, LA); p.set(5, 1, 0, m("caisse_fleurie")); p.set(5, 2, 2, m("filet_sec")); p.set(5, 3, 2, m("filet_sec")); p.libre(6, 1, -1, m("cannes_tonneau")); p.libre(3, 1, -1, m("rouleau_corde"))
    else:
        for a in range(-1, 8): t = "o:toile_blanche" if a % 2 else "spruce_planks"; p.set(a, 5, -1, dal(t)); p.set(a, 6, 0, dal(t)); p.set(a, 6, 1, dal(t, True)); p.set(a, 6, 2, dal(t, True)); p.set(a, 6, 3, dal(t))
        [p.set(a, 1, 0, m("etal_poissons")) for a in range(1, 6)]; [p.set(a, 4, 2, m("tenture_fleur")) for a in ()]; [p.set(a, 5, 2, "air") for a in ()]; p.libre(7, 1, 1, m("tonneau_ferre")); p.libre(7, 2, 1, "packed_ice" if 0 else m("caisse_fleurie")); [p.libre(a, 4, -1, m("fanion_turquoise")) for a in (2, 4)]; p.libre(-1, 1, 1, m("tonneau_ferre"))
def sechoir(p):
    [p.set(a, 1, 0, PC) or p.box(a, 2, 0, a, 5, 0, BIS) for a in (0, 5, 9)]; p.box(-1, 5, 0, 5, 5, 0, bis("x")); p.box(5, 6, 0, 10, 6, 0, bis("x")) if 0 else p.box(5, 5, 0, 10, 5, 0, bis("x")); [p.set(a, 4, 0, m("poissons_suspendus")) for a in (2, 3)]; p.set(1, 4, 0, LP); [p.set(a, y, 0, m("filet_sec")) for a in (6, 7, 8) for y in (3, 4)]; p.set(7, 2, 0, m("filet_sec")); p.libre(1, 1, 0, m("caisse_croix")); p.libre(8, 1, 0, m("tonneau_ferre"))
def barque(x, z, r=0): P(x, 63, z, r).set(0, 0, 0, m("barque"))   # le modele 3D flotte sur l'eau, coque dans la mer
def eau_marches(z0, z1, x=651, y=65):
    """Des marches qui descendent du quai dans la mer."""
    for i in range(6):
        for z in range(z0, z1+1): p = P(x-1+i, y-i, z); s = z in (z0, z1); V[x-1+i-X0, z-Z0, :] = np.where(np.arange(NY)+Y0 > y-i, 0, V[x-1+i-X0, z-Z0, :]); H[x-1+i-X0, z-Z0] = y-i-1; T[x-1+i-X0, z-Z0] = pid(PC); U[x-1+i-X0, z-Z0] = pid(PC); USED[x-1+i-X0, z-Z0] = True; V[x-1+i-X0, z-Z0, y-i-Y0] = pid((PC+"_escalier" if s else "o:falaise_grise_escalier" if i < 3 else "o:tuile_turquoise_escalier")+f"[facing=west,half=bottom,shape=straight{',waterlogged=true' if y-i <= 62 else ''}]")
    for z in (z0-1, z1+1): p = P(x-1, y, z); p.set(0, 1, 0, SPI); p.set(0, 2, 0, LA)
def lanterne_phare(p):
    """Le petit phare en forme de lanterne de pierre."""
    p.sol(-3, -3, 3, 3, None, PC); p.box(-3, 1, -3, 3, 17, 3, "air"); p.box(-3, 1, -3, 3, 1, 3, "o:falaise_grise"); p.box(-2, 2, -2, 2, 2, 2, PC); p.coins(-3, 2, -3, 3, 2, 3, BIS); p.coins(-3, 3, -3, 3, 3, 3, dal(TT)); p.box(-1, 3, -1, 1, 5, 1, PC); p.murs(-1, 6, -1, 1, 6, 1, TT); p.box(-1, 7, -1, 1, 7, 1, PC); p.box(-2, 8, -2, 2, 8, 2, PC); p.murs(-2, 8, -2, 2, 8, 2, dal(PC, True)); p.box(-1, 9, -1, 1, 11, 1, "sea_lantern"); p.murs(-1, 9, -1, 1, 11, 1, "o:vitrail[facing=north]"); p.coins(-1, 9, -1, 1, 11, 1, BIS); [p.box(a, 9, 0, a, 11, 0, "o:vitrail[facing=west]") for a in (-1, 1)]; toiture(p, -1, -1, 1, 1, 13); liane(p, -1, 1, 5, -2, long=4, dens=.8)
def pavillon_ponton(p):
    """Le pavillon au bout du ponton : quatre piliers, garde-corps, toit a deux pentes. 7 x 7, plancher a y = 0."""
    p.box(0, 0, 0, 6, 0, 6, "spruce_planks"); p.murs(0, 0, 0, 6, 0, 6, DO); [p.set(a, 1, b, PC) or p.set(a, 2, b, PC) or p.box(a, 3, b, a, 4, b, BIS) for a in (0, 6) for b in (0, 6)]; [p.box(a, 1, 1, a, 1, 5, FO) for a in (0, 6)]; p.box(1, 1, 6, 5, 1, 6, FO)
    p.murs(0, 5, 0, 6, 5, 6, bis("x")); [p.box(a, 5, 1, a, 5, 5, bis("z")) for a in (0, 6)]; p.pignon(0, 0, 6, 6, 6, TT, "x", 1, DO, 1); [p.set(a, 10, 3, bis("x")) for a in (-1, 7)]; [p.libre(a, 4, -1, LP) for a in ()]; [p.libre(a, 5, b, LP) for a in (-1, 7) for b in (-1, 7)]; [p.set(3, 5, b, bis("z")) for b in range(1, 6)]; p.set(3, 4, 3, LP); liane(p, 0, 1, 4, -1, long=4, dens=.9); [p.set(a, 1, 5, m("banc_pierre")) for a in (2, 3, 4)]
    for a in (0, 6):
        for b in (0, 6): x, z = p.at(a, b); g = int(H[x-X0, z-Z0]); V[x-X0, z-Z0, g+1-Y0:p.y-Y0] = pid("dark_oak_log[axis=y]")
def porte_eau(p):
    """La porte d'eau dans le mur du quai : un arc en gradins, une grille de bois, trois filets d'eau qui tombent dans la mer. 13 de large ; b = 0 est l'eau, b = 1 le mur ; y = 0 est le dessus du quai."""
    p.box(0, -4, 1, 12, 0, 1, PC); [p.box(a, -4, 0, a+1, 1, 0, PC) for a in (0, 11)]; [p.set(a, 2, 0, LA) for a in (0, 12)]; [p.box(a, -4, 1, a, 2, 1, PC) or p.set(a, 1, 0, m("cadre_turquoise")) for a in (2, 3, 9, 10)]; p.box(4, -2, 1, 8, 2, 1, FO); p.box(4, -2, 2, 8, 2, 2, "air"); p.box(4, -2, 3, 8, 3, 3, "o:falaise_grise"); p.box(4, -3, 1, 8, -3, 2, PC); p.box(4, -2, 2, 8, -2, 2, "water"); p.set(4, 2, 1, esc(PC, "west", True)); p.set(8, 2, 1, esc(PC, "east", True))
    p.box(2, 3, 1, 10, 3, 1, PC); p.box(3, 4, 1, 9, 4, 1, PC); p.box(4, 5, 1, 8, 5, 1, PC); p.set(6, 4, 0, m("cadre_turquoise")); [p.set(a, y, 1, esc(TT, f)) for a, y, f in ((1, 3, "east"), (2, 4, "east"), (3, 5, "east"), (11, 3, "west"), (10, 4, "west"), (9, 5, "west"))]; p.box(4, 6, 1, 8, 6, 1, dal(TT)); p.box(5, 6, 1, 7, 6, 1, TT)
    [p.set(a, -2, 1, "water") for a in (4, 6, 8)]; [p.box(a, -3, 0, a, -2, 0, "water[level=8]") for a in (4, 6, 8)]; liane(p, 1, 3, 2, 0, long=5, dens=.8); liane(p, 9, 11, 2, 0, long=5, dens=.8)
# ------------------------------------------------------------------ l'auberge du port et son clocher (la premiere image)
def gradins(p, a0, a1, b, y, f="north"):
    """Un pignon de pierre plus haut que le toit, en marches d'escalier ; une lanterne au sommet."""
    lo, hi, i = a0, a1, 0
    while lo <= hi: p.box(lo, y+i, b, hi, y+i, b, PC); lo < hi and (p.set(lo, y+i+1, b, dal(PC)), p.set(hi, y+i+1, b, dal(PC))); lo += 1; hi -= 1; i += 1
    p.set((a0+a1)//2, y+i, b, PC); p.set((a0+a1)//2, y+i+1, b, LA); (a1-a0) % 2 and p.set((a0+a1)//2+1, y+i, b, PC)
def arc_vitre(p, a0, a1, y0, y1, b, f="north"):
    """Une grande baie a petits carreaux, le haut en arc a gradins."""
    p.box(a0, y0, b, a1, y1, b, f"o:vitrail[facing={f}]"); p.set(a0, y1, b, PC); p.set(a1, y1, b, PC); p.set(a0, y1-1, b, esc(PC, "west", True)); p.set(a1, y1-1, b, esc(PC, "east", True)); a1-a0 > 2 and (p.set(a0+1, y1, b, esc(PC, "west", True)), p.set(a1-1, y1, b, esc(PC, "east", True)))
def auberge_du_port(p):
    """27 x 16. Vu de l'eau : l'appentis de bois a gauche, le grand pignon au milieu avec son porche, le clocher a droite."""
    p.sol(0, 0, 26, 15, None, PC); p.box(-1, 1, -6, 27, 32, 16, "air"); p.box(0, 0, 0, 26, 0, 15, "o:pave_gris"); p.box(0, 0, -5, 26, 0, -1, "o:falaise_grise")
    # la grande salle : a 6..18
    p.box(6, 1, 0, 18, 11, 15, PC); p.box(7, 1, 1, 17, 11, 14, "air"); p.murs(6, 1, 0, 18, 1, 15, "o:falaise_grise"); p.coins(6, 1, 0, 18, 11, 15, SPI); [p.box(a, 2, b, a, 10, b, COL) for a in (6, 18) for b in (0, 15)]; f = p.pignon(6, 0, 18, 15, 12, TT, "z", 1, PC, 1)
    for b in range(3, 15, 4): [p.set(6+i+1, 11+i, b, esc(DO, "west", True)) for i in range(5)]; [p.set(18-i-1, 11+i, b, esc(DO, "east", True)) for i in range(5)]; p.box(7, 11, b, 17, 11, b, bis("x")); p.box(12, 9, b, 12, 10, b, "chain[axis=y]"); p.set(12, 8, b, LP)
    gradins(p, 5, 19, 0, 12); arc_vitre(p, 10, 14, 9, 15, 0); [p.libre(a, 8, -1, "o:jardiniere_rose[facing=north]") for a in range(10, 15)]; gradins(p, 5, 19, 15, 12); arc_vitre(p, 10, 14, 7, 14, 15, "south")
    # le porche : a 9..15, en avant, son pignon a gradins sous la grande baie
    p.box(9, 1, -3, 15, 4, -1, PC); p.box(10, 1, -2, 14, 4, -1, "air"); p.box(11, 1, 0, 13, 3, 0, "air"); p.box(11, 1, -3, 13, 3, -3, "air"); porte(p, 12, -3, m="dark_oak"); [p.box(a, 1, -3, a, 3, -3, DO) for a in (11, 13)]; p.set(12, 3, -3, DO); p.coins(9, 1, -3, 15, 4, -1, COL); [p.set(a, 1, -3, SPI) for a in (9, 15)]; p.set(11, 3, -3, esc(PC, "west", True)); p.set(13, 3, -3, esc(PC, "east", True))
    p.box(10, 5, -2, 14, 5, -1, DO); lo, hi = 8, 16
    for i in range(4): p.box(lo+i, 5+i, -2, lo+i, 5+i, -1, esc(TT, "east")); p.box(hi-i, 5+i, -2, hi-i, 5+i, -1, esc(TT, "west")); p.box(lo+i, 5+i, -3, hi-i, 5+i, -3, PC); p.set(lo+i, 6+i, -3, dal(PC)); p.set(hi-i, 6+i, -3, dal(PC))
    p.box(12, 8, -3, 12, 8, -1, PC); p.set(12, 9, -3, LA); p.set(12, 6, -3, "o:frise_turquoise"); [p.libre(a, 3, -4, m("applique")) for a in (10, 14)]; p.box(10, 0, -5, 14, 0, -4, "o:falaise_grise"); p.set(12, 4, -2, LP); [p.libre(a, 1, -4, m("caisse_fleurie")) for a in (9, 15)]; [p.libre(a, 4-j, -4, m("glycine_rose")) for a in (15, 16) for j in (0, 1)]; [p.libre(a, 7-j, -1, m("lierre_fleuri")) for a in (7, 8, 17) for j in range(4)]
    # l'aile basse et l'appentis de bois : a 19..26
    p.box(19, 1, 3, 23, 6, 13, PC); p.box(19, 1, 4, 22, 5, 12, "air"); p.box(18, 1, 5, 18, 4, 7, "air"); p.set(18, 4, 5, esc(PC, "north", True)); p.set(18, 4, 7, esc(PC, "south", True)); p.box(19, 6, 4, 22, 6, 12, DO); p.pignon(19, 3, 23, 13, 7, TT, "z", 1, PC, 1); gradins(p, 18, 24, 3, 7) if 0 else None; p.box(20, 7, 3, 22, 8, 3, PC); p.set(21, 8, 3, "o:vitrail[facing=north]"); p.box(20, 2, 3, 21, 4, 3, "o:vitrail[facing=north]"); p.box(23, 2, 6, 23, 4, 7, "o:vitrail[facing=east]"); p.box(23, 2, 10, 23, 4, 11, "o:vitrail[facing=east]")
    for a in range(18, 27):
        for b in range(-3, 3): y = 4+(b+3)//2; (a > 18 or b < 0) and (p.set(a, y, b, dal(TT, (b+3) % 2 == 1)) if b < 2 else p.set(a, y, b, dal(TT, True)))
    p.box(18, 3, -3, 26, 3, -3, bis("x")); [p.box(a, 1, b, a, 3, b, BIS) for a, b in ((26, -3), (22, -3), (18, -3), (26, 2))]; [p.set(a, 3, -2, LP) for a in (20, 24)]; [p.set(a, 1, 1, m(e)) for a, e in ((19, "caisse_croix"), (20, "caisse_croix"), (21, "tonneau_ferre"), (24, "tonneau_ferre"), (25, "caisse_croix"))]; p.set(20, 2, 1, m("caisse_croix")); p.set(24, 2, 1, m("panier_osier")); [p.set(26, 1, b, FO) for b in (-2, -1, 0, 1)]; [p.libre(a, 3, -4, m("grappes_rose")) for a in (18, 19, 21, 23)]; [p.libre(a, 2, -4, m("glycine_rose")) for a in (18, 19, 21)]
    # le clocher : a 0..5, b 4..9
    p.box(0, 1, 4, 5, 20, 9, PC); p.box(1, 1, 5, 4, 20, 8, "air"); p.murs(0, 1, 4, 5, 1, 9, "o:falaise_grise"); p.coins(0, 1, 4, 5, 20, 9, COL); p.murs(0, 10, 4, 5, 10, 9, "o:frise_grecque"); p.box(2, 1, 4, 2, 2, 4, "air"); porte(p, 2, 4, m="dark_oak"); p.libre(2, 3, 3, dal(TT, True)); [arc_vitre(p, 2, 3, 6, 8, b, f_) for b, f_ in ((4, "north"), (9, "south"))]; p.box(0, 14, 6, 0, 15, 7, "o:vitrail[facing=west]"); [p.box(2, 14, b, 3, 15, b, f"o:vitrail[facing={f_}]") for b, f_ in ((4, "north"),)]
    p.box(0, 21, 4, 5, 21, 9, PC); p.murs(-1, 21, 3, 6, 21, 10, dal(PC)); p.box(0, 22, 4, 5, 25, 9, "air"); p.coins(0, 22, 4, 5, 25, 9, PC); p.murs(0, 26, 4, 5, 26, 9, PC); [p.set(a, 25, b, esc(PC, g, True)) for a, g in ((1, "west"), (4, "east")) for b in (4, 9)]; [p.set(a, 25, b, esc(PC, g, True)) for a in (0, 5) for b, g in ((5, "north"), (8, "south"))]; p.murs(0, 22, 4, 5, 22, 9, FO); p.coins(0, 22, 4, 5, 25, 9, PC); p.box(1, 26, 5, 4, 26, 8, DO); p.set(2, 25, 6, m("cloche")); p.set(3, 25, 7, LP)
    toiture(p, 0, 4, 5, 9, 27); [p.set(1, y, 8, "ladder[facing=north]") for y in range(1, 22)]; p.set(1, 21, 8, "ladder[facing=north]")
    for y in (5, 11, 16): p.box(1, y, 5, 4, y, 8, "spruce_planks"); p.set(1, y, 8, "ladder[facing=north]"); p.libre(3, y+1, 7, m("tonneau_ferre"))
    cheminee(p, 17, 11, 11, 17, PC, True)
    # dedans : le comptoir aux cles sous la mezzanine, la cheminee, les arches ouvertes sur l'eau
    p.box(7, 0, 1, 17, 0, 14, "o:dallage_clair"); p.box(19, 0, 4, 22, 0, 12, "o:dallage_clair"); p.box(7, 5, 9, 17, 5, 14, "spruce_planks"); p.box(7, 5, 9, 17, 5, 9, bis("x")); [p.box(a, 1, 9, a, 4, 9, BIS) for a in (9, 15)]; p.box(8, 6, 9, 17, 6, 9, FO); p.set(9, 6, 9, bis("y")); p.set(15, 6, 9, bis("y")); [p.set(a, 7, 9, LA) for a in (9, 15)]
    for i in range(5): p.box(7, 1, 5+i-1 if 0 else 4+i, 7, 1+i, 4+i, "spruce_planks"); p.set(7, 1+i, 4+i, esc("spruce_planks", "south")); p.set(8, 2+i, 4+i, FO) if 0 < i < 5 else None
    p.box(7, 5, 9, 7, 5, 9, "spruce_planks"); p.box(7, 6, 6, 7, 9, 9, "air"); p.set(7, 6, 9, "air"); PASSAGES.append((p.at(8, 3), p.y, p.at(9, 11), p.y+5))
    [p.set(a, 1, 11, m("comptoir")) for a in (10, 11, 12, 13, 14)]; [p.set(a, 2, 11, e) for a, e in ((10, m("vase_cerisier")), (12, m("livre_ouvert")), (14, LA))]; [p.set(a, 1, 10, m("fanion_turquoise")) for a in (11, 13)]; [p.set(a, 3, 14, m("porte_cles")) for a in (11, 12, 13)]; [p.set(a, 2, 14, m("porte_cles")) for a in (11, 12, 13)]; [p.set(a, 1, 14, m("commode")) for a in (11, 12, 13)]; [p.box(a, 1, 14, a, 3, 14, m("etagere_livres")) for a in (10, 14)]
    q = p.sub(17, 0, 2, 1); foyer3(q); p.set(16, 3, 3, m("vase_cerisier", "west")) if 0 else None; p.box(17, 4, 2, 17, 4, 4, dal(PC)); p.set(17, 5, 2, "candle[candles=3,lit=true]"); p.set(17, 5, 4, VC); [p.set(16, 1, b, T_ if 0 else m("tabouret_turquoise")) for b in (1,)]
    for a, b in ((10, 3), (10, 6), (14, 6)): p.set(a, 1, b, m("table_nappe", "east")); p.set(a+1, 1, b, m("table_nappe", "east")); p.set(a, 2, b, LA); p.set(a+1, 2, b, VC); [p.set(a+i, 1, b+j, m("chaise_turquoise", g)) for i in (0, 1) for j, g in ((-1, "south"), (1, "north"))]
    tapis = [p.libre(a, 1, b, m("tapis_"+("creme" if a in (11, 14) or b in () else "turquoise"))) for a in range(11, 15) for b in (8, 9, 10)]; [p.set(7, 8, b, m(e, "east")) for b, e in ((3, "tenture_fleur"), (12, "tenture_fleur"))]; [p.set(17, 8, b, m("tenture_fleur", "west")) for b in (7, 12)]; [p.libre(17, y, 6, m("glycine_rose", "west")) for y in (4, 5, 6)]; [p.libre(17, y, 7, m("lierre_fleuri", "west")) for y in (5, 6)]
    for a in (8, 12, 15): baldaquin(P(*p.at(a, 14)[:1], p.y+5, p.at(a, 14)[1], p.r)) if 0 else (lit(p, a, 6, 13, "south", "pink"), p.set(a+1, 6, 14, m("chevet")), p.set(a+1, 7, 14, LA)); [p.box(a, 6, 12, a, 7, 14, "o:panneau_coulissant[facing=east]") for a in (11, 14)]; [p.set(a, 6, 10, m("tapis_rose")) for a in range(9, 17)]
    for b in (5, 6, 9, 10): p.set(22, 1, b, "barrel[facing=up]"); p.libre(22, 2, b, "barrel[facing=west]") if b % 2 else None
    p.set(19, 1, 11, m("rayon")) if 0 else None; [p.box(a, 1, 12, a, 3, 12, m("etagere_"+k_)) for a, k_ in ((19, "pots"), (20, "bouteilles" if 0 else "pain"), (21, "colis"))]; p.set(20, 5, 8, LP); [p.set(20, 1, b, m("tapis_turquoise")) for b in range(5, 11)]
    [p.set(a, 4, b, m("applique", g)) for a, b, g in ((7, 2, "east"), (7, 12, "east"), (17, 8, "west"), (17, 13, "west"))]
# ------------------------------------------------------------------ l'assemblage
G3 = ("o:pave_gris", "o:pave_gris", "o:pave_clair")
def mur_de(x, z0, z1, y, bas):
    """Le parapet d'une terrasse, face a la mer, et la glycine qui en tombe."""
    for z in range(z0, z1+1):
        if V[x-X0, z-Z0, y+1-Y0] > 1 or not H[x-X0, z-Z0] == y or H[x+1-X0, z-Z0] >= y: continue
        p = P(x, y, z); k = (z-z0) % 7 == 0; p.set(0, 1, 0, SPI if k else "o:barriere_creme[facing=east]"); k and p.set(0, 2, 0, LA)
        if R.random() < .6 and H[x+1-X0, z-Z0] < y-1: g = pick("glycine_rose", "glycine_rose", "glycine_lilas", "lierre_fleuri", "lierre"); [p.libre(1, -j, 0, f"o:{g}[facing=east]") for j in range(int(R.integers(1, 5))) if y-j > H[x+1-X0, z-Z0]]
def cerisier_de_place(x, z):
    i, k = I(x, z); y = int(H[i, k]); t = MOD["cer_m"][int(R.integers(len(MOD["cer_m"])))]; [T.__setitem__((i+a, k+b), pid("grass_block")) for a in range(-1, 2) for b in range(-1, 2)]; ii, kk, yy = i+t.p[:, 0], k+t.p[:, 2], y+1+t.p[:, 1]-Y0; m_ = (V[ii, kk, yy] <= 1) & (yy+Y0 > y); V[ii[m_], kk[m_], yy[m_]] = t.v[m_]
    p = P(x, y, z); [p.libre(a, 1, b, m("banc_pierre", f)) for a, b, f in ((0, -2, "north"), (0, 2, "south"), (2, 0, "east"), (-2, 0, "west"))]; [p.libre(a, 1, b, "pink_petals[facing=north,flower_amount=4]") for a in range(-4, 5) for b in range(-4, 5) if R.random() < .3]
def batir():
    A, B, C = 65, 70, 75
    return
    plat(538, 12, 571, 48, C, G3); plat(572, -34, 605, 96, B, G3); plat(606, -34, 644, 96, A, G3); plat(645, -34, 651, 96, A, ("o:pave_clair", "o:pave_gris"), PC, 0)
    for x in range(606, 652):  # la promenade se termine par un quai droit dans l'eau
        for z in (-34, 96): U[x-X0, z-Z0] = pid(PC)
    s = (slice(652-X0, 700-X0), slice(-34-Z0, 97-Z0)); prof = 60-(X[s]-652)*.16+1.2*noise(X[s]/9, Z[s]/9, 5); H[s] = np.minimum(H[s], prof).astype(np.int16)
    # la place et sa mosaique
    dessin(613, 17, 641, 43, "cccccccccccccccccccccccccccccc|cggggggggggggggggggggggggggggc", c="o:mosaique_creme") if 0 else None
    for x in range(612, 645):
        for z in range(14, 47):
            a, b = abs(x-628), abs(z-30); k = a+b
            e = "o:mosaique_turquoise" if k in (9, 10, 15) or (a == 15 or b == 15) and (a+b) % 3 == 0 else "o:mosaique_creme" if k in (8, 11, 14, 16) else "o:mosaique_rose" if a == b == 11 or k == 13 and a in (0, 13) else None
            if e and max(a, b) <= 15: T[x-X0, z-Z0] = pid(e)
    for z in range(-34, 97):
        for x, e in ((640, "o:mosaique_creme"), (651, PC)): T[x-X0, z-Z0] = pid(e)
        if not 26 <= z <= 34: T[645-X0, z-Z0] = pid("o:mosaique_turquoise" if z % 4 == 0 else "o:mosaique_creme")
    fontaine_ely(P(628, A, 30)); marches(P(614, A, 26, 1), 9, 9, 5); marches(P(580, B, 26, 1), 9, 9, 5)
    for z in range(24, 38): T[581-X0:606-X0, z-Z0] = np.where((X[581-X0:606-X0, z-Z0]+z) % 6 == 0, pid("o:mosaique_turquoise"), np.where((X[581-X0:606-X0, z-Z0]-z) % 6 == 0, pid("o:mosaique_creme"), T[581-X0:606-X0, z-Z0]))
    auberge_du_port(P(642, A, -33, 1)); batisse(P(621, A, -30, 1), 15, 12, 2, 1, "z", enseigne="potion"); batisse(P(613, A, 51, 0), 19, 13, 1, 2, veranda=True, enseigne="fleur"); batisse(P(626, A, 72, 1), 13, 11, 2, 3, "z", porte_a=3, enseigne="poisson")
    batisse(P(597, B, -20, 1), 15, 12, 2, 4, "z", balcon=True); batisse(P(597, B, 2, 1), 13, 11, 1, 4, "z"); batisse(P(597, B, 47, 1), 13, 11, 2, 4, "z", balcon=True)
    s_puits(P(610, A, -10)); s_sanctuaire(P(617, A, 2, 0)) if 0 else s_sanctuaire(P(610, A, 3, 2)) if 0 else None; s_portique(P(619, A, 9)); s_etal(P(640, A, 73, 1)); s_garde(P(630, A, 94, 2)) if 0 else None
    temple(P(562, C, 19, 1))
    # le jardin du haut : un bassin nourri par la terrasse, un pont, un kiosque, une treille
    for x in range(576, 603):
        for z in range(68, 90):
            r = np.hypot((x-588)/11.5, (z-79)/9)*(1+.12*np.sin(x*.9)+.1*np.sin(z*1.3)); i, k = x-X0, z-Z0
            if r < 1: V[i, k, B-1-Y0:B+1-Y0] = 2; V[i, k, B-2-Y0] = pid("gravel"); T[i, k] = pid("gravel"); H[i, k] = B-2; R.random() < .13 and V.__setitem__((i, k, B+1-Y0), pid(pick("o:lotus[facing=north]", "lily_pad", "o:nenuphar_fleuri[facing=east]")))
            elif r < 1.35: T[i, k] = pid(pick("grass_block", "moss_block")); H[i, k] = B; USED[i, k] = True; V[i, k, B+1-Y0] = pid(pick("o:roseau", "o:azalee" if 0 else "fern", "o:bruyere", "o:lys_blanc", "short_grass", "o:falaise_moussue_dalle[type=bottom]"))
    [V.__setitem__((588-X0+i, slice(70-Z0, 89-Z0), slice(B+1-Y0, B+7-Y0)), 0) for i in range(-2, 3)]; pont_ely(P(587, B, 70), 19); kiosque(P(576, B, 86)) if 0 else kiosque(P(595, B, 88)) if 0 else None
    pergola_ely(P(590, B, 64), 9) if 0 else None; pergola_ely(P(594, B, 90), 9); s_the(P(573, B, 91, 3)) if 0 else None; s_gloriette(P(581, B, 96, 2)) if 0 else s_gloriette(P(577, B, 88)); s_fontaine(P(578, B, 54, 1)); s_tour(P(582, B, -32, 1)); s_abri(P(577, B, -2, 1)); s_sanctuaire(P(579, B, -16, 1)); [toro(P(x, B, z), 0, 0) for x, z in ((574, 68), (602, 68), (603, 88))]
    # les quais
    for z0, z1 in ((28, 32),):
        for x in range(652, 692):
            for z in range(z0, z1+1): V[x-X0, z-Z0, A-Y0] = pid("spruce_planks"); (x % 6 == 0 and z in (z0, z1)) and V.__setitem__((x-X0, z-Z0, slice(int(H[x-X0, z-Z0])+1-Y0, A-Y0)), pid("dark_oak_log[axis=y]"))
            x < 688 and [V.__setitem__((x-X0, z-Z0, A+1-Y0), pid(m("borne_amarrage") if x % 6 == 0 else m("cordage", "north"))) for z in (z0, z1)]
        for z in range(18, 43):
            for x in range(688, 692): V[x-X0, z-Z0, A-Y0] = pid("spruce_planks"); (z % 6 == 0 and x in (688, 691)) and V.__setitem__((x-X0, z-Z0, slice(int(H[x-X0, z-Z0])+1-Y0, A-Y0)), pid("dark_oak_log[axis=y]"))
            V[691-X0, z-Z0, A+1-Y0] = pid(m("borne_amarrage") if z % 6 == 0 else m("cordage", "east")); (z < 28 or z > 32) and V.__setitem__((688-X0, z-Z0, A+1-Y0), pid(m("borne_amarrage") if z % 6 == 0 else m("cordage", "east")))
        for z in (29, 30, 31): V[688-X0, z-Z0, A+1-Y0] = 0
    q = P(652, A, 0)
    for z in range(-34, 97):
        if not 28 <= z <= 32: P(651, A, z).libre(0, 1, 0, m("borne_amarrage") if z % 5 == 0 else m("cordage", "east"))
    V[651-X0, 28-Z0:33-Z0, A+1-Y0] = 0; [V.__setitem__((x-X0, z-Z0, A+1-Y0), pid(m("borne_amarrage"))) for x, z in ((652, 28), (652, 32))]
    grue_port(P(647, A, 6, 1)); echoppe(P(645, A, 47, 1), "poisson"); echoppe(P(645, A, 58, 1), "peche"); sechoir(P(648, A, 68, 1)); barque(655, 10); barque(664, 36, 1); barque(655, 46, 2); barque(655, 60); barque(676, 25, 3)
    for x, z, e in ((648, -20, "caisse_croix"), (648, -19, "caisse_croix"), (649, -20, "tonneau_ferre"), (648, 2, "tonneau_ferre"), (648, 3, "rouleau_corde"), (649, 2, "carton_blanc"), (648, 80, "caisse_croix"), (648, 81, "tonneau_ferre"), (649, 81, "tonneau_ferre"), (648, 13, "boite_lettres")): P(x, A, z).libre(0, 1, 0, m(e, "east"))
    P(648, A, -20).set(0, 2, 0, m("caisse_croix")); P(648, A, 81).set(0, 2, 0, m("panier_osier"))
    lanterne_phare(P(647, A, -37+3)) if 0 else None; plat(645, -48, 653, -35, A, ("o:pave_clair", "o:pave_gris"), PC, 0); lanterne_phare(P(649, A, -42)); porte_eau(P(652, A, -26, 1)) if 0 else None
    pavillon_ponton(P(686, A, 43)); s_cabane(P(651, A, 84, 1)); eau_marches(74, 80)
    for x, z in ((692, 22), (692, 38)): barque(x+3, z-4)
    # les arbres, les lampadaires, les bancs et les lanternes
    for x, z in ((637, 19), (637, 41), (617, 17), (617, 43), (602, 38), (602, 22)): cerisier_de_place(x, z) if 0 or USED[x-X0, z-Z0] else None
    for x, z, r in ((606, -4, 2), (604, 60, 0), (590, 20, 0), (590, 40, 0), (579, 0, 0), (579, 60, 0)): p = P(x, int(H[x-X0, z-Z0]), z, r); all(p.get(a, k, 0) <= 1 for a in (-1, 0, 1) for k in (1, 4, 5)) and lampadaire(p, x == 643)
    for x, z, f in ((622, 20, "south"), (634, 20, "south"), (622, 40, "north"), (634, 40, "north")): p = P(x, A, z); [p.libre(a, 1, 0, m("banc_pierre", f)) for a in (-1, 0, 1)]; [p.libre(a, 1, 0, m("caisse_fleurie", f)) for a in (-2, 2)]
    for z in (-1, 14, 24, 36, 46, 56, 67, 82): potence(None, 643, z, 'east')
    for x, z, f in ((607, -14, 'east'), (607, 12, 'east'), (607, 66, 'east'), (609, 92, 'east')): potence(None, x, z, f)
    p = P(607, A, 48); p.libre(0, 1, 0, m("fontaine_bambou", "east")); p.libre(0, 1, 1, m("trio_amphores", "east")); p.libre(0, 1, 3, m("jarre")); [toro(P(x, y, z), 0, 0) for x, y, z in ((616, A, 23), (616, A, 37), (583, B, 22), (583, B, 38))]
    mur_de(605, -34, 96, B, A); mur_de(571, 12, 48, C, B)
    global LIEUX
    print("quartier :", {k: v for k, v in INT.STATS.items()}, "passages", len(PASSAGES))
