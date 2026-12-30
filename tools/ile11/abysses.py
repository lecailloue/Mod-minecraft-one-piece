"""Sous la mer d'Elyshimasi, au large de la plage de l'ouest : au fond d'un gouffre, le sanctuaire des abysses, adosse a la falaise ; sur la pente au-dessus, une epave ou poussent les coraux.
Le sanctuaire garde une salle pleine d'air : on y entre par un couloir noye, on en sort la tete hors de l'eau. Une colonne de bulles le signale a la surface et aide a remonter."""
from ruines import *
from jardins import cases_de
import sys
RA = np.random.default_rng(6203); CXA, CZA, FA = -404, 703, 3   # le milieu de la facade, le niveau du parvis
PA, PM, DA = "o:pierre_antique", "o:pierre_antique_moussue", "o:dallage_antique"; SG = ("soleil", "vague", "poisson", "porteur", "barque", "cristal", "flamme", "oeil"); LIEUX_A = {}
gr = lambda n: f"o:pierre_gravee_{SG[n % 8] if isinstance(n, int) else n}"; ha = lambda p=.5: RA.random() < p; pa = lambda: PM if ha(.18) else PA
W = lambda o: o[:-1]+",waterlogged=true]" if o[-1] == "]" else o+"[waterlogged=true]"
COUL = ("rose", "orange", "violet", "cyan", "jaune", "rouge"); VIF = ("tube", "brain", "bubble", "fire", "horn")
BRAN = [f"o:mer_branche_{c}" for c in COUL]; ROCA = ("o:falaise_grise", "tuff", "deepslate", "o:falaise_moussue", "tuff", "stone")
def eau(x, y, z): v = int(V[x-X0, z-Z0, y-Y0]); return v in (0, 2) and H[x-X0, z-Z0] < y < 63
def mer_(x, y, z, o):
    """Pose une chose de la mer si la case est dans l'eau."""
    if eau(x, y, z): V[x-X0, z-Z0, y-Y0] = pid(o); return True
def corail(x, y, z, r, n=1.):
    """Un buisson de corail : un coeur de blocs vivants, des branches et des eventails dessus et autour."""
    k = int(RA.integers(6)); a_ = int(RA.integers(5)); c = f"o:mer_corail_{COUL[k]}"
    for a in range(-3, 4):
        for b in range(-3, 4):
            h = int(round((r-np.hypot(a, b))*1.1*n+RA.uniform(-.4, .5)))
            if h < 1: continue
            i, q = I(x+a, z+b); g = int(H[i, q])
            if abs(g-y) > 3: continue
            for j in range(1, h+1): eau(x+a, g+j, z+b) and V.__setitem__((i, q, g+j-Y0), pid(c if (a+b+j) % 4 else f"{VIF[a_]}_coral_block"))
            u = RA.random(); mer_(x+a, g+h+1, z+b, BRAN[k] if u < .45 else f"{VIF[a_]}_coral[waterlogged=true]" if u < .62 else f"{VIF[(a_+2) % 5]}_coral_fan[waterlogged=true]" if u < .78 else "sea_pickle[pickles=3,waterlogged=true]" if u < .88 else "o:mer_anemone")
def grappe_mer(x, z, c, L, r, d=(0, 1, 0), dy=-1):
    """Un cristal geant plante dans le fond : sa lueur porte loin dans le noir."""
    d = np.array(d, float); d /= np.linalg.norm(d); a = np.cross(d, (0, 1, .2)) if abs(d[1]) < .98 else np.array((1., 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); y0 = int(H[I(x, z)])+dy; m = int(L+r+2); e = pid(f"o:cristal_{c}")
    for u in range(-m, m+1):
        for w in range(-m, m+1):
            for j in range(-3, m+1):
                p = np.array((u, j, w), float); t = p@d; q0, q1 = abs(p@a), abs(p@b); rr = r*np.clip((L-t)/(L*.3), 0, 1)
                if -3 < t < L and max(q0, q0*.5+q1*.866) < max(rr, .35): i, k = I(x+u, z+w); y = y0+j; H[i, k] < y < 62 and V[i, k, y-Y0] in (0, 2) and V.__setitem__((i, k, y-Y0), e)
def lueur(x, y, z, n=12): "--vues" in sys.argv or mer_(x, y, z, f"light[level={n},waterlogged=true]")
def site():
    """Le fond du gouffre : un parvis plat, une paroi raide autour, des roches sombres, du sable qui luit entre les dalles."""
    s = (slice(CXA-46-X0, CXA+47-X0), slice(CZA-34-Z0, CZA+46-Z0)); a, b = X[s]-CXA, Z[s]-CZA; n1 = noise(X[s]/6., Z[s]/6., 6204); d = np.maximum(np.abs(a)/21., np.abs(b-4)/21.)*.6+np.hypot(a/21., (b-4)/21.)*.4+.07*n1; h = H[s]; f = FA+np.maximum(0, (d-1)*21*2.1+n1*1.2*(d > 1.02)); m = d < 2.2
    nou = np.where(d <= 1.02, FA, np.minimum(h, np.rint(f))); nou = np.where((b < -10) & (d > 1.02), np.where(h < FA, FA, np.minimum(h, np.rint(f))), nou); c = m & ((nou < h) | (h < FA)); H[s] = np.where(c, nou, h).astype(np.int16); DEMI[s] &= ~m; V[s][c] = 0; R_ = np.array([pid(o) for o in ROCA]); q = np.clip((n1*.5+.5+.25*(rnd[s]-.5))*6, 0, 5).astype(int)
    T[s] = np.where(m & (d > 1.02), R_[q], np.where(d <= 1.02, np.where(n1+.5*rnd[s] > .55, pid("o:sable_luisant"), np.where(n1 > -.5, pid(DA), pid("o:mer_vase"))), T[s])); U[s] = np.where(m, R_[(q+1) % 6], U[s]); USED[s] |= d < 1.3
    pe = np.maximum.reduce([H[s]-np.roll(H[s], u, k) for u in (-1, 1) for k in (0, 1)]); paroi = m & (pe >= 3)
    for i, k in zip(*np.nonzero(paroi & (rnd[s] < .10))): x, z = i+s[0].start+X0, k+s[1].start+Z0; y = int(H[s][i, k]); [mer_(x+u, y-int(RA.integers(0, 3)), z+w, f"{VIF[int(RA.integers(5))]}_coral_wall_fan[facing={g},waterlogged=true]") for (u, w), g in (((0, -1), "north"), ((0, 1), "south"), ((1, 0), "east"), ((-1, 0), "west")) if H[I(x+u, z+w)] < y-2 and ha(.6)]
def temple():
    """La facade a six colonnes, son fronton brise ; derriere, la salle d'air sous sa voute, qu'on rejoint par le couloir noye et le puits."""
    p = P(CXA, FA, CZA)
    def B(a0, y0, b0, a1, y1, b1, o=None):
        for a in range(a0, a1+1):
            for y in range(y0, y1+1):
                for b in range(b0, b1+1): p.set(a, y, b, o or pa())
    for q, (w, b0, b1) in enumerate(((15, -7, 20), (14, -6, 20), (13, -5, 20))):   # le podium : trois marches
        B(-w, q, b0, w, q, b1); [p.set(a, q+1, b0, W(esc(PA, "south"))) for a in range(-w, w+1) if q < 2 or ha(.9)]; [p.set(sg*w, q+1, b, W(esc(PA, "east" if sg < 0 else "west"))) for sg in (-1, 1) for b in range(b0+1, 6) if ha(.85)]
    B(-13, 2, -4, 13, 2, 20, None)
    # la grande salle : l'interieur se decrit d'abord (la salle carree, sa coupole ronde, l'abside de la sirene) ; tout ce qui le touche devient mur ou verre, la mer n'entre pas
    CB = 15; vues = "--vues" in sys.argv; oct_ = lambda a, b: max(abs(a), abs(b-CB), (abs(a)+abs(b-CB))/1.42); BR, MB, VE = "o:bronze_marin", "o:marbre", "o:verre_abysses"; VO = ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0))
    ab_ = lambda a, y, b: abs(a) <= 6 and 20 <= b <= 32 and (y <= 14 or a*a+(y-14.5)**2 <= 6.75**2)
    def dedans(a, y, b):
        if y < 8: return False
        if ab_(a, y, b): return True
        return abs(a) <= 10 and abs(b-CB) <= 10 if y <= 15 else y <= 25 and np.hypot(a, b-CB) <= 8.3*np.sqrt(1-((y-15.5)/10.)**2)
    IN = {(a, y, b) for a in range(-10, 11) for y in range(8, 27) for b in range(4, 34) if dedans(a, y, b)}
    B(-13, 2, 20, 13, 2, 26); B(-12, 3, 3, 12, 15, 27); B(-8, 3, 27, 8, 7, 34)
    peau = {}; bord = IN
    for ep in (1, 2):
        n_ = {(a+u, y+v, b+w) for a, y, b in bord for u, v, w in VO}-IN-set(peau); bord = {q for q in n_ if q[1] >= 7}
        for q in bord: peau[q] = ep
    def matiere_(a, y, b, ep):
        """Le mur de marbre jusqu'au tambour ; au-dessus, le verre entre huit nervures de bronze ; l'abside reste de pierre."""
        abside = b >= 23 and any(ab_(a+u, y+v, b+w) for u, v, w in VO+((2, 0, 0), (-2, 0, 0), (0, 2, 0), (0, 0, 2)))
        if y >= 16 and not abside:
            if ep == 2: return None
            c = abs(b-CB); return DA if y == 16 and np.hypot(a, c) > 9.6 else BR if y == 16 or y >= 25 or a == 0 or c == 0 or abs(abs(a)-c) < 1 or y == 21 and np.hypot(a, c) > 6 else VE
        if ep == 2: return pa()
        return MB if y > 14 or 8 < y < 13 else {7: DA, 8: BR, 13: "o:frise_vagues", 14: MB}[y]
    for (a, y, b), ep in peau.items():
        o = matiere_(a, y, b, ep); o and (ep == 1 or p.get(a, y, b) in (0, 2)) and p.set(a, y, b, o)
    for q in IN: p.set(*q, "air")
    # dehors : les pilastres des longs murs, la corniche, la terrasse ou poussent les coraux, le fleuron de la coupole
    for sg in (-1, 1):
        for b in range(4, 28, 4): [p.set(sg*13, y, b, PA) for y in range(3, 15)]; p.set(sg*13, 15, b, W(esc(PA, "east" if sg < 0 else "west"))); p.set(sg*13, 9, b, gr("vague"))
        for b in range(3, 28): p.set(sg*12, 16, b, W(esc(PA, "east" if sg < 0 else "west"))) if ha(.93) else None; p.set(sg*12, 14, b, gr(b % 8)) if b % 2 else None; b % 4 and p.set(sg*13, 15, b, W(dal(PA, True)))
        for b in (5, 25): p.set(sg*11, 16, b, BR); p.set(sg*11, 17, b, "o:cristal_azur"); p.set(sg*11, 18, b, "o:cristal_azur")
    for a in range(-11, 12):
        for b in range(4, 27):
            if p.get(a, 16, b) in (0, 2) and p.get(a, 15, b) > 2 and ha(.30): p.set(a, 16, b, BRAN[int(RA.integers(6))] if ha(.4) else f"{VIF[int(RA.integers(5))]}_coral_fan[waterlogged=true]" if ha(.6) else "o:mer_anemone")
    [p.set(0, y, CB, BR) for y in (26, 27)]; p.set(0, 28, CB, "o:cristal_azur"); p.set(0, 29, CB, "o:cristal_azur")
    for a in range(-12, 13): p.set(a, 15, 2, W(esc(PA, "south", True))); p.set(a, 14, 2, W(dal(PA, True))) if a % 2 else p.set(a, 14, 2, gr((a//2) % 8)); p.get(a, 16, 3) in (0, 2) and p.set(a, 16, 3, W(esc(PA, "south")))
    # le couloir noye, puis le puits rond
    for a in range(-1, 2):
        for b in range(3, CB): [p.set(a, y, b, "water") for y in range(3, 7)]
    PU = {(a, b) for a in range(-2, 3) for b in range(CB-2, CB+3) if abs(a)+abs(b-CB) < 4}
    for a, b in PU: [p.set(a, y, b, "water") for y in range(3, 8)]; p.set(a, 2, b, "o:cristal_azur" if (a, b) in ((0, CB), (2, CB), (-2, CB), (0, CB+2)) else "o:sable_luisant")
    for a in (-2, 2): [p.set(a, y, 2, PA) for y in range(3, 8)]; p.set(a, 7, 2, gr("poisson"))
    [p.set(a, 7, 2, gr("oeil") if a == 0 else PA) for a in (-1, 0, 1)]; [p.set(a, 6, b, W(esc(PA, "west" if a < 0 else "east", True))) for a in (-1, 1) for b in range(3, 12)]; [p.set(0, 2, b, "o:cristal_azur") for b in (5, 10)]
    # le sol : la grande mosaique ronde, le marbre autour, une plate-bande au pied des murs
    lit = lambda a, b: (abs(a) == 10 or b == CB-10) and b < 24
    for a in range(-10, 11):
        for b in range(4, 34):
            if (a, 8, b) in IN and (a, b) not in PU: p.set(a, 7, b, "moss_block" if lit(a, b) else f"o:rond_marin_{a+7:02d}{b-CB+7:02d}" if np.hypot(a, b-CB) < 7.9 else BR if max(abs(a), abs(b-CB)) == 9 and b < 24 else MB if (a+b) % 2 else DA)
    # les murs : neuf mosaiques de cinq blocs sur quatre, vues sans miroir de l'interieur
    for nom, m, q in (("course", 0, -8), ("tragedie", 0, -2), ("disque", 0, 4), ("printemps", 1, -8), ("ete", 1, -2), ("labours", 1, 4), ("hiver", -1, -8), ("automne", -1, -2), ("village", -1, 4)):
        for i in range(5):
            for j in range(4): p.set(*((q+i, 12-j, CB-11) if m == 0 else (11, 12-j, CB+q+i) if m > 0 else (-11, 12-j, CB+q+4-i)), f"o:scene_{nom}_{i}{j}")
    # le plafond du promenoir, ouvert en rond sous la coupole et devant la sirene
    for a in range(-10, 11):
        for b in range(5, 26):
            if (a, 15, b) in IN and not ab_(a, 15, b) and not (abs(a) <= 7 and b >= 20): r = oct_(a, b); r > 6.1 and p.set(a, 15, b, "o:frise_grecque" if r <= 7.1 else BR if max(abs(a), abs(b-CB)) == 10 else MB if (a+b) % 2 else "o:moulure")
    # l'estrade et l'arc de l'abside
    for a in range(-6, 7): p.set(a, 8, 23, esc(MB, "south")); [p.set(a, 8, b, MB if b > 24 or a % 2 else "o:frise_vagues") for b in range(24, 33)]
    for sg in (-1, 1): [p.set(sg*7, y, 25, BR if y in (8, 14) else "o:frise_grecque" if y % 2 else MB) for y in range(8, 15)]
    def sc_(nom, a, y, b, f="north"):
        x, z = p.at(a, b)
        for i, j, k, o in cases_de(nom, x, p.y+y, z, f): V[i-X0, k-Z0, j-Y0] = pid("o:"+o+("" if o == "tronc_corps" else f"[facing={f}]"))
    sc_("sirene", 0, 9, 29); OE = lambda sg: "west" if sg > 0 else "east"
    for sg in (-1, 1): [sc_("colonne_mer", sg*a, 8, CB+b) for a, b in ((3, -7), (7, -3), (7, 3))]; [(sc_("porteuse_mer", sg*9, 8, b, f), p.set(sg*9-c, 13, b-c, f"o:perle_sibylle[facing={f},lit=true]"), PERLES.append([int(v) for v in (p.at(sg*9-c, b-c)[0], p.y+13, p.at(sg*9-c, b-c)[1])])) for b, f, c in ((CB-9, "south", -1), (CB+9, "north", 1))]; sc_("tas_or_grand", sg*4, 8, 21); [sc_("tas_or_petit", sg*a, y, b, f) for a, y, b, f in ((2, 9, 24, "north"), (4, 9, 24, "east"), (6, 9, 24, "south"), (2, 8, 22, "west"), (6, 8, 20, "east"), (6, 9, 27, "west"))]; [sc_("applique_mer", sg*10, 11, CB+b, OE(sg)) for b in (-3, 3)]; sc_("applique_mer", sg*3, 11, CB-10, "south")
    [sc_("panneau_"+n_, sg*6, 10, 27, OE(sg)) for sg, n_ in ((-1, "dauphin"), (1, "poulpe"))]; sc_("lustre_mer", 0, 17, CB); [p.set(0, y, CB, "chain[axis=y]") for y in range(24, 26)]; p.set(0, 9, 24, "@coffre|abysses|north")
    for a, b, o in ((-9, 13, "urne"), (9, 17, "offrandes"), (9, 11, "amphore"), (-9, 18, "jarre"), (-8, 22, "jarre_brisee"), (-6, 7, "lampe_huile"), (5, 10, "tessons")): p.get(a, 8, b) == 1 and p.set(a, 8, b, N_(o))
    # la verdure : une plate-bande fleurie sous les mosaiques, du lierre et des glycines qui pendent du plafond et des corniches
    VD = ("fougere_ely", "petite_fougere", "campanules", "lys_ely", "marguerites_ely", "lavande_jeune", "fougere_ely", "oeillets", "camelia", "gazon_touffe")
    for a in range(-10, 11):
        for b in range(5, 26):
            if p.get(a, 8, b) == 1 and lit(a, b): p.set(a, 8, b, "o:"+VD[int(RA.integers(len(VD)))])
            r = oct_(a, b); bas = p.get(a, 15, b) > 2 and p.get(a, 14, b) == 1
            if bas and 6.1 < r <= 7.1 and ha(.62): L_ = int(RA.integers(1, 4)); g_ = "o:lierre_libre" if ha(.6) else "o:glycine_royale_libre"; [p.get(a, 14-k, b) == 1 and p.set(a, 14-k, b, g_) for k in range(L_)]
            if bas and (abs(a) == 10 or b == CB-10): f = OE(a) if abs(a) == 10 else "south"; [p.get(a, y, b) == 1 and p.set(a, y, b, N_("lierre_long" if y > 13 and q in (3, 9, 10) else "lierre_ely", f)) for q in (min(abs(b-CB) if abs(a) == 10 else 99, abs(a) if b == CB-10 else 99),) for y in ((14, 13, 12, 9) if q in (3, 9, 10) else (14,)) if q in (3, 9, 10) or ha(.8)]
    [p.set(a, 8, b, "o:"+o) for a, b, o in ((-2, CB+1, "lotus_ely"), (2, CB-1, "lotus_ely"), (1, CB+2, "nenuphars_ely"), (-1, CB-2, "lotus_bouton"))]
    if not vues:   # des lueurs, toujours contre un mur ou une colonne : une case isolee serait effacee par les finitions
        for q in (-6, 0, 6): [p.get(*c) == 1 and p.set(*c, "light[level=12]") for c in ((10, 10, CB+q), (-10, 10, CB+q), (q, 10, CB-10))]
        for sg in (-1, 1): [p.get(sg*a, y, b) == 1 and p.set(sg*a, y, b, f"light[level={n}]") for a, y, b, n in ((6, 13, 27, 13), (6, 10, 31, 12), (7, 16, CB-3, 12), (7, 16, CB+3, 12), (3, 16, CB-7, 12))]
    # la facade : les colonnes, l'architrave, le fronton ; des morceaux au sol
    for a, o in ((-12, "debout_lierre"), (-8, "debout_a"), (-4, "debout_b"), (4, "debout_a"), (8, "debout_lierre2"), (12, "rompue")): rl(p, o, a, -2, 3)
    for a, o in ((-12, "poutre_a"), (-8, "poutre_c"), (-4, "poutre_a"), (0, "poutre_b"), (4, "poutre_bout")): rl(p, o, a, -2, 12)
    rl(p, "fronton", -12, -2, 15); rl(p, "veilleur", -5, 1, 3, 2); rl(p, "veilleur", 5, 1, 3, 2)
    for o, a, b, t in (("tombee_a", 10, -11, 1), ("tombee_b", -14, -12, 0), ("tambour", 5, -9, 0), ("tambour", 14, -5, 1), ("tas_a", 11, -5, 0), ("tas_b", -10, -10, 1), ("tas_c", 15, 1, 0), ("rompue_lierre", -17, -7, 0), ("basse", 17, -8, 0), ("tas_d", -17, 2, 2), ("roi_lion", -8, -9, 0), ("roi_amphore", 8, -7, 0)): x, z = p.at(a, b); au_sol(o, x, z, t)
    LIEUX_A["porte"] = p.at(0, -9)
def decor():
    """Ce qui vit autour : les cristaux qui eclairent, les coraux, les algues, les bulles qui montent jusqu'au jour."""
    p = P(CXA, FA, CZA)
    for a, b, c, L, r, d in ((-19, -4, "azur", 13, 1.9, (.25, 1, .2)), (-22, 1, "lilas", 9, 1.4, (.5, 1, 0)), (19, -2, "azur", 11, 1.7, (-.3, 1, .15)), (21, 4, "rose", 8, 1.3, (-.5, 1, 0)), (-20, 14, "azur", 10, 1.5, (.4, 1, -.2)), (18, 15, "lilas", 12, 1.7, (-.3, 1, -.2)), (-12, -15, "azur", 7, 1.2, (.1, 1, .3)), (15, -14, "azur", 8, 1.3, (-.2, 1, .2)), (-26, -12, "rose", 7, 1.2, (.3, 1, .2))): x, z = p.at(a, b); grappe_mer(x, z, c, L, r, d)
    for i in range(46): a, b = int(RA.integers(-27, 28)), int(RA.integers(-22, 14)); x, z = p.at(a, b); k = I(x, z); (abs(a) > 4 or b > -8) and V[k[0], k[1], H[k]+1-Y0] in (0, 2) and not (abs(a) < 15 and b > -7) and corail(x, int(H[k]), z, RA.uniform(1.0, 2.6))
    s = (slice(CXA-32-X0, CXA+33-X0), slice(CZA-30-Z0, CZA+24-Z0))
    for i, k in zip(*np.nonzero(rnd[s] < .34)):   # l'herbe de mer, les fougeres, les grandes algues sur les bords
        x, z = i+s[0].start+X0, k+s[1].start+Z0; y = int(H[s][i, k])+1; u = RA.random(); loin = abs(x-CXA) > 14
        if not eau(x, y, z) or not eau(x, y+1, z): continue
        if loin and u < .13:
            n = int(RA.integers(5, 16)); t = "dore" if noise(np.array(x/12.), np.array(z/12.), 6210) > 0 else "sombre"
            for j in range(n): mer_(x, y+j, z, f"o:mer_kelp_{t}{'_cime' if j == n-1 else ''}")
        else: mer_(x, y, z, "o:mer_herbe" if u < .55 else "o:mer_fougere" if u < .75 else "sea_pickle[pickles=2,waterlogged=true]" if u < .84 else "o:mer_eponge_tube" if u < .92 else "o:mer_bulbe")
    for a in (-11, -5, 0, 5, 11): [lueur(*(lambda q: (q[0], FA+y, q[1]))(p.at(a, b)), 13) for y, b in ((5, -11), (9, -5), (4, -17))]
    [lueur(*(lambda q: (q[0], FA+y, q[1]))(p.at(a, b)), 12) for a, y, b in ((-14, 8, 6), (14, 8, 6), (-14, 8, 14), (14, 8, 14), (0, 21, 8), (-7, 20, 3), (7, 20, 3))]
    x, z = p.at(0, -13); i, k = I(x, z)   # la colonne de bulles
    for u, w in ((0, 0), (1, 0), (0, 1), (1, 1)): V[i+u, k+w, FA+1-Y0:63-Y0] = 0 if "--vues" in sys.argv else pid("bubble_column[drag=false]"); T[i+u, k+w] = pid("soul_sand"); H[i+u, k+w] = FA
    [V.__setitem__((i+u, k+w, FA+1-Y0), pid(W(dal(PA)))) for u in range(-1, 3) for w in range(-1, 3) if u in (-1, 2) or w in (-1, 2)]
    # la descente, balisee : des bornes et des cristaux, de la baie jusqu'au parvis
    for n, (x, z) in enumerate(((-398, 628), (-410, 640), (-400, 652), (-411, 664), (-399, 676))): au_sol(("basse", "souche", "rompue", "basse", "souche")[n], x, z, n); grappe_mer(x+4, z+1, ("azur", "lilas", "azur", "rose", "azur")[n], 5+n % 2*2, 1.1, (.15*(-1)**n, 1, .1)); lueur(x+2, int(H[I(x+2, z)])+3, z, 12); [corail(x+a, int(H[I(x+a, z+b)]), z+b, RA.uniform(1, 2)) for a, b in ((-4, 2), (6, -3))]
    LIEUX_A["sanctuaire"] = (CXA, FA+3, CZA-19)
def epave(x0=-456, z0=650, cap=28., gite=17.):
    """L'epave : une coque de vingt-huit blocs, couchee sur la pente, brisee en deux ; ses membrures, son pont creve, son mat couche, son coffre au fond de la cale."""
    y0 = int(np.median(H[x0-6-X0:x0+7-X0, z0-6-Z0:z0+7-Z0]))+1; n = 20; g = np.arange(-n, n+1); A_, J_, B_2 = np.meshgrid(g, np.arange(-6, 17), g, indexing="ij"); M_ = {}
    def coque(p, avant):
        """p : (…, 3) dans le repere du navire (u : vers la proue, w : le haut, v : le travers) ; rend la matiere."""
        u, w, v = p[..., 0], p[..., 1], p[..., 2]; k = np.clip(1-np.abs(u/14.6)**2.7, 0, 1); bas_ = 1.6*np.clip((np.abs(u)-8)/6, 0, 1)**2; plat = 8.0+2.2*np.clip((np.abs(u)-7)/7, 0, 1)**1.5; wh = np.clip((w-bas_)/6.2, 0, 1); be = 5.0*k**.62*wh**.48; o = np.zeros(u.shape, int)
        dedans = (w > bas_-.4) & (w < plat); peau = dedans & (np.abs(v) < be+.55) & (np.abs(v) > be-.62); quille = (np.abs(v) < .7) & (w > bas_-1.1) & (w < bas_+.5) & (np.abs(u) < 14.8); pont = (np.abs(w-6.4) < .5) & (np.abs(v) < be); cote = dedans & (np.abs((u+30) % 3.4-1.7) < .55) & (np.abs(v) < be-.4) & (np.abs(v) > be-1.5) & (w < 6.4)
        trou = noise(u/3.1+(40 if avant else 0), (w*1.4+v*.8)/3., 6220); o[cote] = 3; o[pont & (trou < .10)] = 2; o[peau & (trou < .42)] = 1; o[quille] = 4; o[(np.abs(w-plat+.3) < .55) & (np.abs(np.abs(v)-be) < .75) & (trou < .5) & (k > .02)] = 4
        o[(np.hypot(u-4.5, v) < .75) & (w > .5) & (w < 10.5) & avant] = 5; dents = 1.3*noise((w+v*1.7)/1.4, u*0+3., 6221); return np.where((u > 1.0+dents) if avant else (u < -1.4+dents), o, 0)
    for avant, dc, dg, dp, dep in ((True, 0, 0, -6, (0, 0, 0)), (False, 15, 9, 7, (-1.2, -.6, 1.2))):   # les deux moitiés : la poupe a tourne et s'est enfoncee
        c, gi, ta = np.radians((cap+dc, gite+dg, dp)); Ry = np.array(((np.cos(c), 0, np.sin(c)), (0, 1, 0), (-np.sin(c), 0, np.cos(c)))); Rx = np.array(((1, 0, 0), (0, np.cos(gi), -np.sin(gi)), (0, np.sin(gi), np.cos(gi)))); Rz = np.array(((np.cos(ta), -np.sin(ta), 0), (np.sin(ta), np.cos(ta), 0), (0, 0, 1))); R_ = Ry@Rz@Rx
        for haut, dy in ((0, .25), (1, .75)): q = np.stack([A_-dep[0], J_+dy-dep[1], B_2-dep[2]], -1)@R_; M_[avant, haut] = coque(q, avant)
    MA_ = {1: ("dark_oak", "spruce"), 2: ("spruce", "spruce"), 3: ("spruce", "spruce"), 4: ("dark_oak", "dark_oak"), 5: ("spruce", "spruce")}; nb = 0
    for avant in (True, False):
        b_, h_ = M_[avant, 0], M_[avant, 1]
        for i, j, k in zip(*np.nonzero((b_ > 0) | (h_ > 0))):
            x, y, z = x0+A_[i, j, k], y0+J_[i, j, k], z0+B_2[i, j, k]; ii, kk = I(x, z); o = int(b_[i, j, k] or h_[i, j, k])
            if y <= H[ii, kk] or V[ii, kk, y-Y0] not in (0, 2): continue
            m = MA_[o][int(rnd[ii, kk]*97+y*31) % 5 == 0]; plein = b_[i, j, k] and h_[i, j, k]; V[ii, kk, y-Y0] = pid((f"{m}_planks" if o in (1, 2) else f"stripped_{m}_log[axis=y]" if o == 5 else f"{m}_wood") if plein else f"{m}_slab[type={'bottom' if b_[i, j, k] else 'top'},waterlogged=true]"); nb += 1; USED[ii, kk] = True
            if RA.random() < .05: [mer_(x, y+1, z, BRAN[int(RA.integers(6))])]
    # le mat casse, couche vers le large ; la voile en lambeaux ; ce que la cale a laisse
    for t in range(15): x, z = x0+8+int(round(t*.8)), z0-3-int(round(t*.62)); y = max(int(H[I(x, z)])+1, y0+1-t//4); mer_(x, y, z, "stripped_spruce_wood"); t in (7, 8) and [mer_(x+u, max(y, int(H[I(x+u, z+u)])+1), z+u, "stripped_spruce_log[axis=x]") for u in range(-3, 4)]; t % 3 == 0 and mer_(x, y+1, z, BRAN[t % 6])
    place = lambda a, b, o, up=1: (lambda x, z: next((mer_(x, y, z, o) for y in range(int(H[I(x, z)])+1, y0+9) if eau(x, y, z) and eau(x, y+1, z)), None))(x0+a, z0+b)
    x, z = x0-7, z0+5; y = int(H[I(x, z)])+1
    for a, b, o in ((-7, 5, "@coffre|abysses|south|eau"), (-5, 6, "barrel[facing=up]"), (-9, 4, "barrel[facing=east]"), (-4, 3, "soul_lantern[waterlogged=true]"), (5, -3, "soul_lantern[waterlogged=true]"), (7, -2, "barrel[facing=north]"), (9, -5, "o:mer_anemone")): place(a, b, o)
    [lueur(x0+a, y0+c, z0+b, 11) for a, b, c in ((-6, 4, 4), (6, -4, 4), (0, 0, 5), (0, 9, 5), (-12, -4, 5), (12, 3, 5), (0, 0, 10))]
    for i in range(30): a, b = int(RA.integers(-19, 20)), int(RA.integers(-17, 18)); k = I(x0+a, z0+b); USED[k] or corail(x0+a, int(H[k]), z0+b, RA.uniform(1.0, 2.3))
    grappe_mer(x0-15, z0+9, "azur", 8, 1.3, (.2, 1, -.1)); grappe_mer(x0+15, z0-9, "lilas", 6, 1.1, (-.2, 1, .1)); LIEUX_A["epave"] = (x0+4, y0+9, z0+15); print("  epave", nb, "blocs, le pied a", y0)
SIB = {}   # les endroits du rite, lus par world/Sibylles.java
def crypte():
    """La salle de la Sibylle, sous le fond de la mer, derriere le sanctuaire : une rotonde noyee a mi-jambe, sa voute crevee d'ou tombe le jour, des colonnes aux bandeaux d'or, deux tridents, l'autel au S, le trepied.
    Un passage scelle y mene, derriere le dauphin de l'abside."""
    Y = 5; CC = 60; p = P(CXA, Y, CZA+CC); q0 = P(CXA, FA, CZA); PN, PO, BD = "o:pierre_noyee", "o:pierre_noyee_moussue", "o:bandeau_noye"; vues = "--vues" in sys.argv; pn = lambda k=.3: PO if ha(k) else PN; W_ = lambda q: q[:-1]+",waterlogged=true]" if "[" in q else q+"[waterlogged=true]"
    n2 = lambda u, v, g: float(noise(np.array(float(u)), np.array(float(v)), g)); R_ = lambda a, b: 14.6+1.5*n2(np.arctan2(b, a)*2.2, 3., 6301); haut = lambda a, b: 15.4-6.4*(np.hypot(a, b)/15.)**3+1.1*n2(a/3.1, b/3.1, 6302); trou = lambda a, b: np.hypot(a, b-1) < 4.5+1.2*n2(a/1.9, b/1.9, 6303)
    IN = {(a, y, b) for a in range(-17, 18) for b in range(-17, 18) if np.hypot(a, b) <= R_(a, b) for y in range(1, int(haut(a, b))+1)}; PU = {(a, b) for a in range(-7, 8) for b in range(-7, 9) if trou(a, b)}
    # le passage : un couloir voute qui descend le long du roc, tourne, et debouche au bord de la rosace
    CO = {}   # (a, b) -> la hauteur du sol
    for b in range(28, 41):   # le mur de la grande salle est en 26, sa doublure en 27 : on n'y touche pas
        for a in range(-11, -8): CO[a, b-CC] = 6 if b <= 29 else max(1, 6-(b-28)//2)
    for a, b0 in ((-7, 26), (-8, 27)): [CO.setdefault((a, b-CC), 6) for b in range(b0, b0+3)]
    for a in range(-11, 2): [CO.setdefault((a, b-CC), 1) for b in range(38, 41)]
    for a in range(-1, 2): [CO.setdefault((a, b-CC), 1) for b in range(41, 49)]
    PASS = {(a, y, b) for (a, b), h in CO.items() for y in range(h+1, h+5) if not (abs(a) != 0 and y == h+4 and a in (-1, 1) and b > -20)}
    # la coque : tout ce qui touche au vide devient mur ; la mer ne passe pas
    VO = ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0)); VIDE = IN | PASS; peau = {}
    for a, y, b in VIDE:
        for u, v, w in VO:
            c = (a+u, y+v, b+w)
            if c not in VIDE: peau[c] = (a, y, b) in PASS
    gard = {(x-CXA, y+FA-Y, z-CZA-CC) for x, y, z in ()}
    for (a, y, b), cou in peau.items():
        if cou and (b+CC <= 29 and a >= -8 or b+CC <= 27 and p.get(a, y, b) > 2): continue   # le mur de l'abside reste celui du sanctuaire
        n1 = n2(a/3.7+y/5., b/3.7, 6305); o = pn(.28) if cou or n1 > -.10 or y <= 0 else ("deepslate", "tuff", "o:falaise_grise", "o:falaise_moussue")[int(np.clip(1.6+3.2*n2(a/4.6+3, (b+y)/4.2, 6309), 0, 3))]; p.set(a, y, b, o)
        if cou:   # deux rangs de plus la ou le couloir sort du roc
            for u, v, w in VO:
                c = (a+u, y+v, b+w); x, z = p.at(c[0], c[2])
                if c not in VIDE and c not in peau and int(H[I(x, z)]) < Y+c[1] and not (c[2]+CC <= 35 and c[0] >= -8 or c[2]+CC <= 27 and p.get(*c) > 2): p.set(*c, pa())
    for c in VIDE: p.set(*c, "air")
    # la voute crevee : l'eau au-dessus, tenue par un verre qu'on ne voit pas ; un anneau de blocs casses
    for a, b in PU:
        x, z = p.at(a, b); h = int(H[I(x, z)])-Y; t = int(haut(a, b))
        for y in range(t, max(h, t+2)+1): p.set(a, y, b, "air" if y < t+2 else "o:verre_abysses" if y == t+2 else "water")
        T[I(x, z)] = pid("water") if h > t+2 else T[I(x, z)]
    for a in range(-8, 9):
        for b in range(-8, 10):
            if (a, b) not in PU and any((a+u, b+w) in PU for u, w in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1))): t = int(haut(a, b)); [p.set(a, y, b, pn(.5)) for y in range(t+1-int(RA.integers(1, 4)), t+4)]
    # l'eau a mi-jambe, le fond
    for a, y, b in IN:
        if y == 1: p.set(a, 1, b, "water"); u = RA.random(); p.set(a, 0, b, "o:sable_luisant" if u < .10 else "o:cristal_azur" if u < .125 and np.hypot(a, b) > 6 else pn(.35)); u < .24 and np.hypot(a, b) > 4 and p.set(a, 1, b, "sea_pickle[pickles=2,waterlogged=true]" if u > .21 else "o:mer_herbe")
    # les gradins ecroules, a gauche et a droite : de quoi se mettre au sec
    for a, y, b in sorted(IN):
        if y != 1 or abs(a) < 6.5 and b < 9 or b < -11: continue
        r = np.hypot(a, b); h = (r-10.2)*.95+2.2*n2(a/2.6, b/2.6, 6307)+(1.0 if abs(a) > 9 else 0); m = int(np.floor(h*2)/2)
        if h < .6: continue
        [p.set(a, k, b, pn(.42)) for k in range(1, max(1, m)+1) if (a, k, b) in IN]; f = h-np.floor(h); (a, m+1, b) in IN and m >= 1 and f > .5 and p.set(a, m+1, b, (PO if ha(.4) else PN)+"_dalle[type=bottom]")
    # la rosace, le seuil, les dalles seches de l'autel et du trepied
    for a in range(-4, 5):
        for b in range(-4, 5): np.hypot(a, b) < 4.75 and p.set(a, 1, b-9, f"o:rosace_noyee_{a+4}{b+4}")
    for (a, b), h in CO.items():
        for y in range(h-3 if h > 1 else 0, h+1): (a, y, b) not in VIDE and not (b+CC <= 28 and a >= -8) and p.set(a, y, b, pn(.2))
        if h == 1 and b > -20 and np.hypot(a, b+9) >= 4.75: p.set(a, 1, b, pn(.2))
        if 1 < h < 6 and CO.get((a, b+1), h) < h: p.set(a, h, b, PN+"_escalier[facing=north,half=bottom,shape=straight,waterlogged=false]")
    for a in range(3, 10): [p.set(a, 1, b, pn(.35)) for b in range(-9, -3) if (a, 1, b) in IN and not (a in (3, 9) and b in (-9, -4))]
    for a in range(-8, -2): [np.hypot(a+5.5, b+4.5) < 2.7 and p.set(a, 1, b, BD if 1.6 < np.hypot(a+5.5, b+4.5) else "o:marbre") for b in range(-8, -1)]
    def colonne(a, b, casse=0):
        t = max(int(haut(a, b))+2, 8) if not casse else casse
        for y in range(1, t+1):
            large = y <= 1 or y >= t-1 and not casse or y in (4, 5, 11); [p.set(a+u, y, b+w, BD if y in (4, 11) else PN if y == 5 else pn(.24)) for u in (-1, 0, 1) for w in (-1, 0, 1) if (large and y != 5) or not (u and w) or (y == 5 and False)]
        for u in range(-2, 3): [p.get(a+u, 1, b+w) in (1, 2) and p.set(a+u, 1, b+w, PN+"_dalle[type=top,waterlogged=true]") for w in range(-2, 3) if max(abs(u), abs(w)) == 2]
    for a, b, c in ((9, -7, 0), (-9, -7, 0), (11, 3, 0), (-11, 3, 7)): colonne(a, b, c)
    # les deux portiques aux tridents
    for sg in (-1, 1):
        for a in (4, 8): [p.set(sg*a, y, 9, BD if y == 6 else pn(.25)) for y in range(1, 9)]; [p.set(sg*a+u, 1, 9+w, pn(.3)) for u in (-1, 0, 1) for w in (-1, 0, 1)]
        for a in range(3, 10): p.set(sg*a, 9, 9, pn(.3)); p.set(sg*a, 10, 9, (PN+"_dalle[type=bottom]") if ha(.7) else "air"); p.set(sg*a, 9, 8, PN+"_escalier[facing=south,half=top,shape=straight,waterlogged=false]")
        for a in range(5, 8): [p.set(sg*a, y, 10, pn(.3)) for y in range(4, 9)]; [p.set(sg*a, 7-j, 9, f"o:trident_noye_{(7-a if sg > 0 else a-5)}{j}") for j in range(3)]; p.set(sg*a, 8, 9, PN)
    # l'autel et le trepied
    def sc_(nom, a, y, b, f="north"):
        x, z = p.at(a, b)
        for i, j, k, o in cases_de(nom, x, p.y+y, z, f): V[i-X0, k-Z0, j-Y0] = pid("o:"+o+("" if o == "tronc_corps" else f"[facing={f}]"))
    sc_("autel_sibylle", 6, 2, -6); p.set(-5, 2, -4, "o:trepied_sibylle[facing=north,lit=false]")
    # ce qui pend et ce qui pousse : glycines, lierre, racines, un tambour tombe
    for a, y, b in sorted(IN):
        r = np.hypot(a, b)
        if (a, y+1, b) in IN or (a, b) in PU or r < 6.2 or p.get(a, y, b) != 1: continue
        if ha(.17 if b < 1 and abs(a) > 4 else .055): g_ = "o:glycine_royale_libre" if b < 3 and ha(.78) else "o:lierre_libre"; [p.get(a, y-k, b) == 1 and p.set(a, y-k, b, g_) for k in range(int(RA.integers(2, 7)))]
    for g_, (a, b) in enumerate(((13, 5), (12, 8), (14, 1), (-13, 8))):
        x, y, z = a, 10-g_, b
        for k in range(17): p.get(x, y, z) in (1, 2) and p.set(x, y, z, "mangrove_roots[waterlogged=%s]" % str(y == 1).lower()); u = RA.random(); y -= u < .62; x += int(RA.integers(-1, 2)) if u > .5 else 0; z += int(RA.integers(-1, 2)) if u > .7 else 0; y = max(1, y)
    for a, y, b in ((3, 2, 5), (-4, 2, 6), (5, 2, 1), (-7, 2, 1), (1, 2, 7)): p.get(a, 1, b) == 2 and p.get(a, y, b) == 1 and p.set(a, y, b, "o:nenuphars_ely")
    if not vues:
        for a, y, b, n in ((0, 15, 1, 15), (3, 14, 3, 14), (-3, 14, -1, 14), (0, 14, 4, 14), (7, 6, -8, 8), (-7, 6, -8, 8), (6, 6, 8, 9), (-6, 6, 8, 9), (13, 5, -1, 7), (-13, 5, -1, 7), (0, 3, 13, 7), (0, 4, -13, 8), (-9, 8, -27, 9), (-10, 6, -22, 8), (-4, 4, -21, 8)): p.get(a, y, b) == 1 and p.set(a, y, b, f"light[level={n}]")
    # le dauphin et le mur derriere lui : le passage scelle
    por = [(a, y, b) for a in (-6, -7, -8) for y in range(9, 13) for b in range(26, 29) if (a, b) != (-8, 26)]; mo = lambda pp, a, y, b: (lambda x, z: [int(x), int(pp.y+y), int(z)])(*pp.at(a, b))
    [q0.set(a, y, b, "o:marbre" if a == -7 else pa()) for a, y, b in por if a < -6]; SIB.update(porte=[mo(q0, *c) for c in por], trepied=mo(p, -5, 2, -4), centre=mo(p, 0, 1, 1), autel=mo(p, 6, 2, -6), seuil=mo(p, 0, 2, -9), rayon=13, perles=PERLES, jour=mo(p, 0, 17, 1))
    LIEUX_A["crypte"] = tuple(mo(p, 0, 2, -12)); q = (slice(CXA-19-X0, CXA+20-X0), slice(CZA+22-Z0, CZA+80-Z0), slice(3-Y0, 36-Y0)); GARDE.append((q, V[q].copy()))
PERLES, GARDE = [], []
def rends():
    """Le menage des plages efface ce qui tient par un coin (les bras du lustre, le trident) : on le remet."""
    for q, a in GARDE: m = (a != 0) & (V[q] == 0); V[q][m] = a[m]; print("abysses : rendu", int(m.sum()), "cases")
def abysses():
    if not dedans_(CXA, CZA, 50): return
    epave(); site(); temple(); decor(); crypte(); q = (slice(CXA-14-X0, CXA+15-X0), slice(CZA+1-Z0, CZA+37-Z0), slice(3-Y0, 36-Y0)); GARDE.append((q, V[q].copy())); print("abysses : sanctuaire", LIEUX_A.get("sanctuaire"), "epave", LIEUX_A.get("epave"))
