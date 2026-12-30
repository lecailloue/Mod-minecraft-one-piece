"""Sous la mer d'Elyshimasi, au large de la plage de l'ouest : au fond d'un gouffre, le sanctuaire des abysses, adosse a la falaise ; sur la pente au-dessus, une epave ou poussent les coraux.
Le sanctuaire garde une salle pleine d'air : on y entre par un couloir noye, on en sort la tete hors de l'eau. Une colonne de bulles le signale a la surface et aide a remonter."""
from ruines import *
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
    # la cella : des murs epais, des pilastres, une corniche, le toit en gradins ; rien n'y manque, sinon la mer entrerait
    B(-9, 3, 3, 9, 15, 19); B(-8, 16, 4, 8, 16, 18); B(-6, 17, 5, 6, 17, 17); B(-3, 18, 6, 3, 18, 16)
    for a in range(-9, 10): p.set(a, 15, 2, W(esc(PA, "south", True))); p.set(a, 14, 2, W(dal(PA, True))) if a % 2 else p.set(a, 14, 2, gr((a//2) % 8)); p.set(a, 16, 3, W(esc(PA, "south"))) if abs(a) < 9 else None
    for sg in (-1, 1):
        for b in range(4, 19, 4): [p.set(sg*10, y, b, PA) for y in range(3, 15)]; p.set(sg*10, 15, b, W(esc(PA, "east" if sg < 0 else "west"))); p.set(sg*10, 9, b, gr("vague"))
        for b in range(3, 20): p.set(sg*9, 16, b, W(esc(PA, "east" if sg < 0 else "west"))) if ha(.9) else None; b % 4 and p.set(sg*9, 12, b, gr(b % 8)) if b % 4 == 2 else None
    # le couloir noye, puis le puits
    for a in range(-1, 2):
        for b in range(3, 13): [p.set(a, y, b, "water") for y in range(3, 7)]
    for a in (-2, 2): [p.set(a, y, 2, PA) for y in range(3, 8)]; p.set(a, 7, 2, gr("poisson"))
    [p.set(a, 7, 2, gr("oeil") if a == 0 else PA) for a in (-1, 0, 1)]; [p.set(a, 6, b, W(esc(PA, "west" if a < 0 else "east", True))) for a in (-1, 1) for b in range(3, 10)]
    for a in range(-1, 2):
        for b in range(10, 13): p.set(a, 7, b, "water")
    [p.set(a, 3, 9, "sea_lantern") for a in ()]; p.set(0, 2, 6, "o:cristal_azur"); p.set(0, 2, 11, "o:cristal_azur")
    # la salle : de l'air, un sol dalle, la voute, les fresques, l'autel et son coffre
    for a in range(-7, 8):
        for b in range(5, 18):
            for y in range(8, 14): p.set(a, y, b, "air")
            if not (abs(a) < 2 and 10 <= b <= 12): p.set(a, 7, b, gr("vague") if max(abs(a), abs(b-11)*1.) == 2 and abs(a) <= 2 and abs(b-11) <= 2 else DA if ha(.85) else PA)
            if abs(a) == 7 or b in (5, 17): p.set(a, 13, b, esc(PA, "west" if a == -7 else "east" if a == 7 else "north" if b == 5 else "south", True))
            elif abs(a) < 6 and 6 < b < 16: p.set(a, 14, b, "air")
    for a in (-7, 7):
        for b in (5, 9, 13, 17): [p.set(a, y, b, PA) for y in range(8, 13)]; p.set(a, 12, b, gr("cristal"))
    for i in range(9):
        for j in range(3): [p.set(a, 11-j, 7+i, f"o:fresque_{i}{j}") for a in (-8, 8)]
    B(-3, 8, 15, 3, 8, 17, PA); [p.set(a, 8, 14, esc(PA, "south")) for a in range(-3, 4)]; p.set(0, 9, 16, "@coffre|abysses|north"); [p.set(a, 9, 16, o) for a, o in ((-2, N_("urne")), (2, N_("offrandes")))]; [p.set(a, 9, 17, PA) or p.set(a, 10, 17, "o:cristal_azur") or p.set(a, 11, 17, "o:cristal_azur") for a in (-3, 3)]; [p.set(a, y, 17, gr(("vague", "poisson", "vague")[y-10]) if a == 0 else PA) for a in (-1, 0, 1) for y in range(9, 13)]
    for a, b, o in ((-5, 7, "jarre"), (5, 7, "jarre_brisee"), (-6, 11, "ossements"), (6, 12, "tessons"), (-5, 15, "amphore"), (5, 15, "lampe_huile"), (4, 9, "tessons")): p.set(a, 8, b, N_(o))
    for a, b, c in ((-6, 6, "azur_a"), (6, 6, "lilas_b"), (-6, 16, "lilas_c"), (6, 16, "azur_b"), (-4, 12, "azur_c"), (4, 13, "rose_c")): p.set(a, 8, b, N_("grappe_"+c)) if p.get(a, 8, b) == 1 else None
    [p.set(a, 14, b, N_("grappe_azur_pend")) for a, b in ((-3, 9), (3, 13), (0, 11))]; "--vues" in sys.argv or [p.set(a, y, b, "light[level=11]") for a, y, b in ((-6, 11, 9), (6, 11, 13), (6, 11, 9), (-6, 11, 13))]   # contre les pilastres : une case isolee serait effacee par les finitions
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
def abysses():
    if not dedans_(CXA, CZA, 50): return
    epave(); site(); temple(); decor(); print("abysses : sanctuaire", LIEUX_A.get("sanctuaire"), "epave", LIEUX_A.get("epave"))
