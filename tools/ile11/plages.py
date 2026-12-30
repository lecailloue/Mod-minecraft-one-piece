"""Les plages d'Elyshimasi (relief.PLAGES) : voiles d'ombrage et transats, ponton a banniere, pavillons, rochers casses, bois flotte, coquillages,
fleurs et fougeres de l'arriere-plage, et l'ecume au bord de l'eau tout autour de l'ile."""
from jardins import *
from relief import PLAGES, NOMP, GENRES, SP, LP, GP, QP, AP, ZONE, NUL
R = np.random.default_rng(1977); SABLE = np.array([pid(q) for q in ("o:sable_ely", "o:sable_humide", "o:galets_blancs")]); C_, G_, M_ = "o:falaise_claire", "o:falaise_grise", "o:falaise_moussue"
gx_, gz_ = np.gradient(nd.gaussian_filter(np.where(ZONE, SP, 0), 5))
def vers_mer(i, k): a, b = -gx_[i, k], -gz_[i, k]; return ("east" if a > 0 else "west") if abs(a) > abs(b) else ("south" if b > 0 else "north")
def aplanit(x0, z0, x1, z1):
    """Une petite aire de sable bien plate ; rend sa hauteur, ou rien si le terrain bouge trop."""
    s = (slice(x0-X0, x1+1-X0), slice(z0-Z0, z1+1-Z0)); h = H[s]
    if min(s[0].start, s[1].start) < 6 or max(s[0].stop, s[1].stop) > N-6 or not h.size or h.max()-h.min() > 1 or USED[s].any() or (WL[s] > 0).any() or not np.isin(T[s], SABLE).all() or h.min() < 62: return None
    y = int(np.median(h)); V[s][..., y+1-Y0:y+9-Y0] = 0; H[s] = y; DEMI[s] = False; T[s] = SABLE[0]; return y
def salon(x, z, f):
    """Une voile et ses deux transats, tournes vers la mer."""
    lat = 3 if f in ("north", "south") else 2; pro = 5-lat; y = aplanit(x-lat, z-pro, x+lat, z+pro)
    if y is None: return False
    if not sculpture("voile_plage", x, y+1, z, f, True): return False
    for e in (-1, 1): a, b = ((e, 0) if f in ("north", "south") else (0, e)); dx, dz = D4[f]; sculpture("transat", x+a-dx*0, y+1, z+b-dz*0, f, True)
    dx, dz = D4[f]; a, b = x-dx*(pro+0)+(lat if dz else 0), z-dz*(pro+0)+(lat if dx else 0); H[I(a, b)] = y; DEMI[I(a, b)] = False; V[(*I(a, b), slice(y+1-Y0, y+4-Y0))] = (pid(N_("lanterne_pierre")), pid(N_("lanterne_pierre_haut")), 0) if V[(*I(a, b), y+1-Y0)] <= 1 else V[(*I(a, b), slice(y+1-Y0, y+4-Y0))]   # un brasero, pour le soir
    USED[x-lat-X0:x+lat+1-X0, z-pro-Z0:z+pro+1-Z0] = True; return True
def chaos(x, z, r, h, mats=(C_, C_, G_), alongee=1.):
    """Des blocs de pierre entasses en gradins, par colonnes de deux ou trois, comme au bord des criques."""
    g = int(R.integers(1000)); t = R.random()*3.14; e = int(r*max(1, alongee))+2; ca, sa = np.cos(t), np.sin(t)
    for a in range(-e, e+1):
        for b in range(-e, e+1):
            i, k = I(x+a, z+b)
            if not (6 < i < N-6 and 6 < k < N-6) or USED[i, k] or WL[i, k] > 0: continue
            ca_, cb_ = (a+x+((b+z)//2 % 2))//2, (b+z)//2; n = ((ca_*73856093 ^ cb_*19349663 ^ g*83492791) & 0xffff)/65535; u, v = (2*(ca_-x/2)+.5)*ca+(2*(cb_-z/2)+.5)*sa, -(2*(ca_-x/2)+.5)*sa+(2*(cb_-z/2)+.5)*ca; d = np.hypot(u/alongee, v)/r
            q = (1-d*(.75+.5*n))*h+.9*(n-.5)
            if q < .35: continue
            y = max(62 if H[i, k] < 62 else int(H[i, k]), 0); top = int(np.floor(y+q)); top = max(top, int(H[i, k])+1); m = mats[int(n*997) % len(mats)]; V[i, k, H[i, k]+1-Y0:top+1-Y0] = pid(m)
            if H[i, k] < 62: V[i, k, H[i, k]+1-Y0:63-Y0] = pid(M_ if n < .45 else G_)
            H[i, k] = top; T[i, k] = pid(m); U[i, k] = pid(m); DEMI[i, k] = False; V[i, k, top+1-Y0:top+6-Y0] = 0
            if q % 1 > .55 and n > .4: V[i, k, top+1-Y0] = pid(m+"_dalle[type=bottom]")
            ROC_[i, k] = True
ROC_ = np.zeros((N, N), bool)
def ponton_plage(x, z, L=27, y=63):
    """Le ponton de la plage, vers l'est : planches sur pieux, lanternes, une plate-forme au bout, la banniere et une echelle."""
    PO_ = f"{POU}[axis=y]"; p = P(x, y, z)
    def pieu(a, b, h=2, lampe=True): X_, Z_ = x+a, z+b; g = int(H[I(X_, Z_)]); V[(*I(X_, Z_), slice(max(0, g+1-Y0), y+h-Y0))] = pid(PO_); lampe and V.__setitem__((*I(X_, Z_), y+h-Y0), pid(LD))
    for a in range(L):
        w = 2 if a < L-9 else 3
        for b in range(-w, w+1): p.set(a, 0, b, "spruce_planks" if abs(b) < w else "dark_oak_planks"); p.box(a, 1, b, a, 5, b, "air"); USED[I(x+a, z+b)] = True
    for b in range(-2, 3): p.set(-1, 0, b, "spruce_stairs[facing=east,half=bottom,shape=straight]"); p.box(-1, 1, b, -1, 5, b, "air"); USED[I(x-1, z+b)] = True; T[I(x-1, z+b)] = SABLE[1]
    for a in range(4, L-9, 6): pieu(a, -3); pieu(a, 3)
    for a in (L-9, L-1): pieu(a, -4); pieu(a, 4)
    for a in range(L-9, L): p.set(a, 0, -4, "dark_oak_planks") if a not in (L-9, L-1) else None
    sculpture("porte_banniere", x+L-5, y+1, z-3, "north", True); [p.libre(L-1, 1, b, N_("cordage", "east")) for b in (-2, -1, 1, 2, 3)]
    for j in range(int(H[I(x+L-4, z+4)])+1, y+1): V[(*I(x+L-4, z+4), j-Y0)] = pid("ladder[facing=south,waterlogged="+("true" if j <= 62 else "false")+"]")
    [p.set(a, 1, b, N_(e, "west")) for a, b, e in ((L-2, 2, "tonneau_ferre"), (L-3, 3, "caisse_croix"))]
def pavillon(x, z, y, cote="west"):
    """Le kiosque a tuiles turquoise sur un socle de pierre, ouvert vers la mer : coussins et lanternes dedans."""
    p = P(x-3, y, z-3); p.box(-1, 0, -1, 7, 0, 7, PC); p.box(-1, -3, -1, 7, -1, 7, RG); kiosque(p, banc=False); [H.__setitem__(I(x+a, z+b), y) for a in range(-4, 5) for b in range(-4, 5)]; DEMI[x-4-X0:x+5-X0, z-4-Z0:z+5-Z0] = False; USED[x-5-X0:x+6-X0, z-5-Z0:z+6-Z0] = True
    [p.libre(a, 1, b, N_(e)) for a, b, e in ((2, 1, "coussin"), (4, 1, "coussin_rose"), (1, 3, "coussin"), (3, 3, "table_basse_the"), (5, 3, "coussin"), (2, 5, "coussin_rose"), (4, 5, "coussin"))]
    for f, (dx, dz) in D4.items():   # des marches sur chaque cote accessible
        for e in (-1, 0, 1):
            a, b = x+dx*5+(e if dz else 0), z+dz*5+(e if dx else 0)
            if V[(*I(a, b), y-Y0)] <= 1 and H[I(a, b)] in (y-1, y-2): V[(*I(a, b), y-Y0)] = pid(esc(PC, OPP_F[f])); H[I(a, b)] = y-1; USED[I(a, b)] = True
OPP_F = {"north": "south", "south": "north", "east": "west", "west": "east"}
def le_long(nom, a, b, ecart, n, bon):
    """Des emplacements le long d'une plage, a une distance du rivage comprise entre a et b, bien espaces."""
    m = ZONE & (QP == NOMP.index(nom)+1) & (SP > a) & (SP < b) & ~USED & (WL == 0); c = np.argwhere(m); c = c[R.permutation(len(c))]; mis = []
    for i, k in c:
        if len(mis) >= n: break
        if all(np.hypot(i-u, k-v) > ecart for u, v in mis) and bon(int(i), int(k)): mis.append((i, k))
    return len(mis)
def talus():
    """Le sable ne tient pas sur une pente raide : la, de l'herbe, et de la roche dans les a-pics."""
    dif = nd.maximum_filter(H, 5)-nd.minimum_filter(H, 5); m = np.isin(T, SABLE) & ~USED & (WL == 0) & (H > 63) & (S > 5) & (dif >= 3); m |= np.isin(T, SABLE) & nd.binary_dilation(m, iterations=1) & (H > 63) & ~USED & (dif >= 2); r = m & (chute_() >= 2); n = noise(X/8, Z/8, 1990)
    T[m] = np.where(n[m] > .1, pid("o:gazon_sec"), np.where(n[m] > -.3, pid("o:gazon_frais"), pid("o:herbe_rase"))); U[m] = pid("o:terre_profonde"); T[r] = np.where(rnd[r] < .6, pid(C_), pid(G_)); U[r] = pid(C_); print("talus", int(m.sum()))
def chute_(): return np.maximum.reduce([H-np.roll(H, d, a) for d in (-1, 1) for a in (0, 1)])
def structures():
    talus(); chantiers(); cpt = {}
    if ZONE[ILOT_].any() or ILOT_.any():   # la plage de la cite et son ilot
        q = ILOT_ & (H > 63) & np.isin(T, SABLE); T[q] = np.where(rnd[q] < .6, pid(C_), pid(G_)); U[ILOT_ & (H > 62)] = pid(C_)
        for xx in range(628, 652):
            for zz in (22, 23, 24, 25, 26):
                i, k = I(xx, zz)
                if np.isin(T[i, k], SABLE) and (abs(zz-24) < 2 or rnd[i, k] < .5): T[i, k] = pid(PD if rnd[i, k] < .5 else "o:pave_clair"); USED[i, k] = True
        ponton_plage(653, 24); y = int(np.median(H[I(637, 6)[0]-3:I(637, 6)[0]+4, I(637, 6)[1]-3:I(637, 6)[1]+4])); pavillon(637, 6, y+1)
        for x, z in ((644, 14), (649, 5), (643, 34), (646, 43)): cpt["salons"] = cpt.get("salons", 0)+any(salon(x+a, z+b, "east") for a in (0, 1, -1, 2) for b in (0, 1, -1, 2))
        i, k = I(697, 45); y = 66; V[i-5:i+6, k-5:k+6, y+1-Y0:y+12-Y0] = 0; pavillon(697, 45, y+1); s = (slice(i-11, i+12), slice(k-11, k+12)); d = np.hypot(X[s]-697, Z[s]-45); q = (d > 5) & (H[s] >= 66); T[s][q & ~USED[s]] = pid("o:gazon_frais"); volee(P(685, 62, 46, 3), 3, 8, 5)
        chaos(709, 38, 4.5, 4); chaos(707, 54, 4, 3); chaos(688, 36, 3.2, 3); chaos(660, 18, 2.6, 2); chaos(672, 54, 3, 2.5); chaos(706, 45, 3, 5); chaos(660, 60, 2.8, 2)
        arbre_ici("cer_jeune", 691, 39); arbre_ici("cyp_mince", 703, 51); arbre_ici("pin_compact", 702, 38)
    for n, (salons, troncs, branches, rocs) in {"estuaire": (1, 1, 1, 3), "sud du port": (2, 0, 2, 5), "crique blanche": (0, 1, 2, 13), "baie du sud": (4, 1, 4, 9), "embouchure": (1, 4, 6, 7), "baie de l'ouest": (4, 3, 6, 9), "crique des pecheurs": (3, 1, 4, 10), "crique de la cascade": (1, 2, 5, 14), "plage du nord": (0, 4, 5, 9), "pointe du nord": (0, 2, 3, 9)}.items():
        le_long(n, 9, 17, 34, salons, lambda i, k: bool(salon(i+X0, k+Z0, vers_mer(i, k))) and (cpt.__setitem__("salons", cpt.get("salons", 0)+1) or True))
        def bois(quoi, r):
            def f(i, k):
                y = aplanit(i+X0-r, k+Z0-r, i+X0+r, k+Z0+r)
                y is None or print("  bois", quoi, i+X0, y+1, k+Z0)
                return y is not None and sculpture(quoi, i+X0, y+1, k+Z0, FACES[int(R.integers(4))]) and (cpt.__setitem__(quoi, cpt.get(quoi, 0)+1) or True)
            return f
        le_long(n, 5, 17, 26, troncs, bois("bois_flotte", 2)); le_long(n, 3, 15, 18, branches, bois("branche_flottee", 1))
        mats = (C_, C_, G_, "o:falaise_ocre") if n != "crique de la cascade" else (G_, M_, C_)
        le_long(n, -16, 4, 17, rocs, lambda i, k: chaos(i+X0, k+Z0, R.uniform(2.2, 5.2), R.uniform(1.6, 4.6), mats, R.uniform(1, 1.7)) is None); le_long(n, 6, 24, 22, rocs//2, lambda i, k: chaos(i+X0, k+Z0, R.uniform(1.4, 2.6), R.uniform(1.2, 2.2), mats) is None)
    print("plages", cpt, "rochers", int(ROC_.sum()))
def propre():
    for n, (x, z, r, *_) in PLAGES.items():
        if n != "cite" and X0+8 < x-r and x+r < X0+N-8 and Z0+8 < z-r and z+r < Z0+N-8: nettoie(int(x-r), int(x+r), int(z-r), int(z+r))
def sable_plat(x0, z0, x1, z1):
    """Aplanit la greve pour un chantier : tout a la hauteur du premier sable sec, l'eau reste l'eau."""
    s = (slice(x0-X0, x1+1-X0), slice(z0-Z0, z1+1-Z0)); m = ZONE[s] & (SP[s] > .2) & ~USED[s] & (WL[s] == 0); h = np.where(SP[s] > 6, 63, 62); H[s] = np.where(m, h, H[s]); DEMI[s] = np.where(m, (SP[s] > 4.4) & (SP[s] <= 6), DEMI[s]); T[s] = np.where(m, np.where(SP[s] > 3, SABLE[0], SABLE[1]), T[s]); V[s][m] = 0
def pose_sol(nom, x, z, f="south"): y = int(H[I(x, z)])+1; ok = sculpture(nom, x, y, z, f, True); return ok
def hangar(x, z, w=9, d=6):
    """Un hangar de bois ouvert vers la mer : quatre rangs de poteaux, un toit turquoise, des planches et des cordages au sec. (x, z) : le coin nord-ouest."""
    y = int(H[I(x+w//2, z+d-1)]); p = P(x, y, z); po = f"{POU}[axis=y]"; [H.__setitem__(I(x+a, z+b), y) for a in range(-1, w+1) for b in range(-1, d+1)]; DEMI[x-1-X0:x+w+1-X0, z-1-Z0:z+d+1-Z0] = False; p.box(-1, 1, -1, w, 9, d, "air"); p.box(0, 0, 0, w-1, 0, d-1, "spruce_planks"); USED[p.rect(-1, -1, w, d)] = True
    for a in (0, w//2, w-1): [p.box(a, 1, b, a, 4, b, po) for b in (0, d-1)]
    p.box(0, 1, 0, w-1, 1, 0, "dark_oak_planks"); p.box(1, 2, 0, w-2, 3, 0, "spruce_planks"); [p.box(a, 1, 1, a, 2, d-3, "spruce_planks") for a in (0, w-1)]; [p.box(0, 5, b, w-1, 5, b, bis("x")) for b in (0, d-1)]; p.pignon(0, 0, w-1, d-1, 6, TT, "x", 1, "spruce_planks")
    for a in (2, w-3): p.set(a, 4, d-2, N_("lanterne_pendue")) if a != w//2 else None
    [p.libre(a, 1, b, N_(e, f)) for a, b, e, f in ((1, 1, "tonneau_ferre", "south"), (2, 1, "tonneau_ferre", "south"), (1, 2, "rouleau_corde", "south"), (w-2, 1, "caisse_croix", "south"), (w-2, 2, "caisse_croix", "south"), (w-3, 1, "caisse_croix", "south"), (4, 1, "rouleau_corde", "south"))]; p.libre(w-2, 2, 1, N_("panier_osier")); p.libre(1, 2, 1, N_("seau")) if 0 else None
def chantiers():
    """La plage des petits chantiers navals (baie de l'ouest) : trois barques a trois ages, l'atelier, le bois et le goudron ; et un coin de calfatage sur d'autres plages."""
    n = 0
    if X0+30 < -350 and X0+N-30 > -280 and Z0+30 < 470 and Z0+N-30 > 540:
        sable_plat(-345, 473, -292, 506); hangar(-326, 473); c_ = (slice(-313-X0, -303-X0), slice(491-Z0, 505-Z0)); q = ZONE[c_] & (SP[c_] > .2); H[c_] = np.where(q, 62, H[c_]); DEMI[c_] &= ~q; T[c_] = np.where(q, SABLE[1], T[c_]); USED[-313-X0:-303-X0, 491-Z0:524-Z0] = True   # la cale : un couloir de sable humide jusqu'a l'eau
        for e in (("coque_carcasse", -334, 488), ("coque_bordee", -321, 489), ("barque_neuve", -308, 498), ("bigue", -327, 484, "south"), ("pile_planches", -340, 481, "south"), ("pile_planches", -314, 478, "east"), ("etabli_naval", -327, 491, "west"), ("barque_retournee", -313, 486, "south"), ("marmite_goudron", -309, 489), ("sechoir_filets", -341, 497, "south"), ("sechoir_filets", -299, 490, "south"), ("panier_poissons", -304, 496), ("panier_poissons", -303, 498), ("panier_poissons", -338, 499), ("feu_de_plage", -297, 496, "east"), ("branche_flottee", -330, 497, "east")): n += bool(pose_sol(*e))
        for x, z in ((-329, 495), (-315, 495), (-302, 485), (-337, 484)): i, k = I(x, z); y = int(H[i, k])+1-Y0; V[i, k, y] <= 1 and V.__setitem__((i, k, slice(y, y+3)), (pid(N_("lanterne_pierre")), pid(N_("lanterne_pierre_haut")), 0))
        USED[-345-X0:-292-X0, 473-Z0:501-Z0] |= ZONE[-345-X0:-292-X0, 473-Z0:501-Z0]; [barque(x, z, r) for x, z, r in ((-322, 511, 0), (-333, 513, 1), (-296, 516, 0))]
    def coin(i, k):
        x, z = i+X0, k+Z0; y = aplanit(x-5, z-4, x+5, z+4)
        if y is None: return False
        f = vers_mer(i, k); [sculpture(a, x+u, y+1, z+w, g, True) for a, u, w, g in (("barque_retournee", -2, 0, "south"), ("marmite_goudron", 2, 1, f), ("etabli_naval", 3, -3, "north"), ("pile_planches", 4, 3, "east"))]; USED[i-5:i+6, k-4:k+5] = True; return True
    for nom in ("crique des pecheurs", "baie du sud"): n += le_long(nom, 9, 18, 60, 1, coin)
    def seul(quoi, r, dy=0):
        def f(i, k): y = aplanit(i+X0-r, k+Z0-r, i+X0+r, k+Z0+r); return y is not None and bool(sculpture(quoi, i+X0, y+1, k+Z0, FACES[int(R.integers(4))], True))
        return f
    c = {}
    for quoi, r, a, b, ou in (("feu_de_plage", 2, 10, 18, {"cite": 1, "baie du sud": 1, "crique des pecheurs": 1, "embouchure": 1, "plage du nord": 1, "crique de la cascade": 1}), ("chateau_de_sable", 1, 3.5, 7, {"cite": 2, "baie du sud": 2, "baie de l'ouest": 2, "sud du port": 1, "crique des pecheurs": 1, "embouchure": 1}), ("sechoir_filets", 2, 11, 19, {"crique des pecheurs": 2, "baie du sud": 1, "baie de l'ouest": 1}), ("panier_poissons", 1, 5, 12, {"crique des pecheurs": 2, "baie du sud": 2, "estuaire": 1})):
        for nom, m in ou.items(): c[quoi] = c.get(quoi, 0)+le_long(nom, a, b, 14, m, seul(quoi, r))
    print("chantiers", n, c)
def animaux():
    """Des tortues sur les plages, des chats au port et au marche, quelques poules dans les hameaux ; les oiseaux, les papillons et les crabes viennent tout seuls (world/Volieres, SeaLife)."""
    from hameaux import LIEUX_; n = {}
    def bete(x, z, kind):
        i, k = I(x, z)
        if not (6 < i < N-6 and 6 < k < N-6): return
        for a, b in sorted(((a, b) for a in range(-4, 5) for b in range(-4, 5)), key=lambda q: q[0]**2+q[1]**2):
            y = int(H[i+a, k+b])+1; w = V[i+a, k+b, y-Y0:y+2-Y0]
            if (w <= 1).all() and WL[i+a, k+b] == 0 and H[i+a, k+b] >= 62: MOBS.append([x+a, y, z+b, kind]); n[kind] = n.get(kind, 0)+1; return
    for nom, (x, z, r, *_) in PLAGES.items():
        c = np.argwhere(ZONE & (QP == NOMP.index(nom)+1) & (SP > 2) & (SP < 9) & ~USED)
        for i, k in c[R.permutation(len(c))[:2]]: bete(int(i)+X0, int(k)+Z0, "turtle")
    for x, z in ((644, 82), (645, 104), (643, 122), (640, -122), (630, -134), (618, 30), (572, 10)): bete(x, z, "cat")
    for h, q in LIEUX_.items(): bete(q[0]+6, q[2]+4, "cat"); h not in ("cap nord",) and [bete(q[0]+a, q[2]+b, "chicken") for a, b in ((-7, 6), (-9, 8), (-6, 9))]
    print("animaux", n)
def finitions(): propre(); arriere_plage(); coquilles(); ecume(); cascades(); animaux()
def dessus(m):
    """Les cases du masque m dont le sol porte de l'air ou un simple brin a plat : (i, k, hauteur dans V)."""
    i, k = np.nonzero(m); j = H[i, k]+1+DEMI[i, k]-Y0; ras = np.array([v <= 1 or n[:6] == "o:sol_" or n[:9] == "o:gazon_t" for v, n in enumerate(PAL)]); o = ras[V[i, k, j]] & (V[i, k, np.minimum(j+1, NY-1)] <= 1); return i[o], k[o], j[o]
def pose_(i, k, j, noms, u):
    from plantes import P as PL; t = np.array([[pid("o:"+n), pid("o:"+n+"[bas=true]") if PL[n]["genre"] in ("herbe", "plat", "pierre") else pid("o:"+n)] for n in noms], np.uint16); V[i, k, j] = t[(u*len(noms)).astype(int) % len(noms), DEMI[i, k].astype(int)]
def arriere_plage():
    """Derriere le sable : lavandes, marguerites et boutons d'or sur les dunes ; fougeres et feuilles mortes sous les bambous ; herbes hautes chez les oliviers."""
    sol = ~USED & (WL == 0) & (S > 0); n1, n2 = noise(X/11, Z/11, 1980), noise(X/7, Z/7, 1981); r1, r2 = R.random((N, N)), R.random((N, N)); u = S-LP
    g = GENRES.index("dunes"); m = sol & (AP == g) & (u > -2) & (u < 42) & ~np.isin(T, SABLE)
    for nn, l, d in ((n1 > .14, ("lavande_ely", "lavande_ely", "lavande_ely", "herbe_ely"), .80), ((n1 <= .14) & (n2 > .16), ("marguerites_ely", "marguerites_ely", "boutons_or", "herbe_ely"), .62), ((n1 < -.10) & (n2 <= .16), ("boutons_or", "herbe_haute_ely", "herbe_ely", "graminee"), .50)): i, k, j = dessus(m & nn & (r1 < d)); pose_(i, k, j, l, r2[i, k])
    for nom, l, d, a, b in (("bambou", ("fougere_ely", "fougere_ely", "petite_fougere", "fougere_sombre"), .46, -3, 16), ("cascade", ("fougere_ely", "petite_fougere", "fougere_ely", "azalee_pale"), .46, -3, 18), ("olive", ("herbe_dune_ely", "herbe_haute_ely", "lavande_ely", "herbe_dune_ely"), .40, -4, 9), ("galets", ("arbuste", "herbe_dune_ely", "arbuste", "herbe_haute_ely"), .34, -3, 7)):
        i, k, j = dessus(sol & (AP == GENRES.index(nom)) & (u > a) & (u < b) & (n2 > -.12) & (r1 < d)); pose_(i, k, j, l, r2[i, k])
    i, k, j = dessus(sol & np.isin(GP, (GENRES.index("bambou"),)) & ZONE & (S > LP*.35) & (S < LP+3) & (n1 > .02) & (r1 < .50)); pose_(i, k, j, ("feuilles_mortes", "feuilles_mortes", "petales_ely", "sol_feuilles"), r2[i, k])
    i, k, j = dessus(sol & ZONE & np.isin(GP, (GENRES.index("cascade"), GENRES.index("cite"), GENRES.index("olive"))) & (S > 3) & (n2 > .34) & (r1 < .16)); pose_(i, k, j, ("petales_ely", "sol_petales"), r2[i, k])
def coquilles():
    i, k, j = dessus(ZONE & ~USED & (S > .6) & (S < np.minimum(LP*.7, 15)) & np.isin(T, SABLE) & (H == H) & (R.random((N, N)) < np.where(S < 7, .020, .008))); pose_(i, k, j, ("coquillage_ely",), R.random(len(i))); print("coquillages", len(i))
def ecume():
    """L'ecume : la distance au rivage, lissee, aux quatre coins de chaque case du bord (world/Nature.Ecume)."""
    v62, v63 = V[..., 62-Y0], V[..., 63-Y0]; eau_ = (H < 62) & ((v62 == 0) | (v62 == 2)) & (WL <= 62); lab, n = nd.label(eau_); t = np.bincount(lab.ravel()); grand = np.zeros(n+1, bool); grand[1:] = t[1:] > 4000; mer = grand[lab]; del lab
    d = nd.distance_transform_edt(mer)-nd.distance_transform_edt(~mer); d = np.where(d > 0, d-.5, d+.5); d = np.clip(nd.gaussian_filter(d, 1.15), -4, 9); coin = (d+np.roll(d, 1, 0)+np.roll(d, 1, 1)+np.roll(np.roll(d, 1, 0), 1, 1))/4   # le coin (x, z) d'une case
    q = np.clip(np.rint((coin+1.2)/.6), 0, 8).astype(np.int32); a, b, c, e = q, np.roll(q, -1, 1), np.roll(np.roll(q, -1, 0), -1, 1), np.roll(q, -1, 0); lo = np.minimum(np.minimum(a, b), np.minimum(c, e)); hi = np.maximum(np.maximum(a, b), np.maximum(c, e)); ici = (lo < 8) & (hi > 0) & (v63 == 0) & ~((hi == lo) & (hi < 4))
    quai = nd.binary_dilation(USED & ~ZONE & (H >= 63), iterations=3); ici &= ~quai; ici[:3] = ici[-3:] = False; ici[:, :3] = ici[:, -3:] = False; plat_ = (H == 62) & ~DEMI & (S < 40); m1, m2 = ici & mer, ici & plat_ & ~mer; k_ = ((a*9+b)*9+c)*9+e; n = 0
    for m, s in ((m1, "false"), (m2, "true")):
        i, j = np.nonzero(m); u, inv = np.unique(k_[i, j], return_inverse=True); ids = np.array([pid(f"o:ecume[a={w//729},b={w//81%9},c={w//9%9},d={w%9},sable={s}]") for w in map(int, u)], np.uint16) if len(u) else np.zeros(0, np.uint16)
        if len(u): V[i, j, 63-Y0] = ids[inv]
        n += len(i)
    print("ecume", n, "cases, palette", len(PAL))
CHUTES_SON = []
def cascades():
    """Les grandes chutes blanchissent : des filets d'ecume devant l'eau qui tombe, des bouillons a leur pied."""
    t = pid("water[level=8]"); mou = np.zeros(65536, bool); mou[0:2] = True; mou[[i for i, n in enumerate(PAL) if n[:8] in ("o:lierre", "o:mousse", "o:ecume[") or n[:9] == "o:glycine" or "racines_mur" in n]] = True; c = np.argwhere(CHU & (V == t).any(2)); n = 0; b = 0
    for i, k in c:
        if not (4 < i < N-4 and 4 < k < N-4): continue
        js = np.flatnonzero(V[i, k] == t)
        if len(js) < 4: continue
        for f, (dx, dz) in D4.items():
            w = V[i+dx, k+dz]; o = js[mou[w[js]]]; w[o] = pid(f"o:voile_eau[facing={f}]"); n += len(o)
        bas = int(js[0])
        for a in range(-4, 5):
            for e in range(-4, 5):
                d = np.hypot(a, e); w = V[i+a, k+e]; j = bas
                if d < 4.3 and R.random() < 1.05-.24*d and mou[w[j]] and (H[i+a, k+e] < j+Y0-1) and (w[j-1] in (0, 2)): w[j] = pid("o:bouillon_eau"); b += 1
    # la liste des chutes, pour le bruit de l'eau (client/Ambiance.java) : [x, y du pied, z, hauteur]
    h = np.zeros((N, N), int); y0 = np.zeros((N, N), int)
    for i, k in c: js = np.flatnonzero(V[i, k] == t); h[i, k] = len(js) if len(js) >= 4 else 0; y0[i, k] = js[0]+Y0
    l, q = nd.label(nd.binary_dilation(h > 0, iterations=2))
    for a in range(1, q+1): m = (l == a) & (h > 0); m.sum() >= 2 and CHUTES_SON.append([int(round(np.average(X[m], weights=h[m]))), int(y0[m].min()), int(round(np.average(Z[m], weights=h[m]))), int((y0[m]+h[m]).max()-y0[m].min())])
    print("cascades", n, "voiles,", b, "bouillons, chutes", len(CHUTES_SON))
def feux():
    """Plus de lanternes : des feux de bronze a leur place. Sur les piliers une vasque, sous les poutres une vasque pendue, aux murs une vasque en console,
    et le grand brasero a trois pieds au lieu des lampadaires et des lanternes de pierre."""
    def tour(n): return next((f for f in FACES if f"facing={f}" in n), "north")
    lut = np.arange(65536, dtype=np.uint16); base = lambda n: n[2:].split("[")[0] if n[:2] == "o:" else n.split("[")[0]; poteau, haut, pied, tete = set(), set(), set(), set()
    for i, n in enumerate(list(PAL)):
        b = base(n); f = tour(n)
        if b == "lanterne_doree" or b in ("lantern", "soul_lantern") and "hanging=true" not in n: lut[i] = pid(f"o:sc_feu_pilier[facing={f}]")
        elif b in ("lanterne_pendue", "lampe_suspendue") or b == "lantern": lut[i] = pid(f"o:sc_feu_pendu[facing={f}]")
        elif b == "lanterne_murale": lut[i] = pid(f"o:sc_feu_mural[facing={f}]")
        elif b == "lampadaire_potence": poteau.add(i)
        elif b == "lampadaire_bras": haut.add(i)
        elif b == "lanterne_pierre": pied.add(i)
        elif b == "lanterne_pierre_haut": tete.add(i)
    bra = [pid(f"o:{b}[facing=north]") for *_, b in SCULPTURES["sc_brasero_ely"]]; vas = pid("o:sc_feu_pilier[facing=north]"); n = {"brasero": 0, "vasque": 0}; mt = np.zeros(65536, bool); mt[list(poteau | haut | pied | tete)] = True; change = lut != np.arange(65536)
    for a in range(0, N, 64):
        W = V[a:a+64]; c = np.argwhere(mt[W].any(2)); ch = change[W]; n["vasque"] += int(ch.sum()); W[ch] = lut[W[ch]]
        for i, k in c:
            col = W[i, k]; js = np.flatnonzero(mt[col]); g = np.split(js, np.flatnonzero(np.diff(js) > 1)+1)
            for q in g:
                col[q] = 0; j = int(q[0]); libre_ = 0
                while libre_ < 4 and j+libre_ < NY and col[j+libre_] <= 1: libre_ += 1
                if libre_ >= 3: col[j:j+min(4, libre_)] = bra[:min(4, libre_)]; n["brasero"] += 1
                elif libre_: col[j] = vas; n["vasque"] += 1
    print("feux", n)
