"""La grande cite d'Elyshimasi : autour de la place et de la bibliotheque, le village en gradins, la place haute, le pont aux deux tours,
le palais, l'observatoire, le quartier marchand du nord et son temple, le port, le faubourg du sud et le theatre."""
from embellir import *
from jardins import jardins
def village():
    """Quatre gradins dans la pente ; sur chacun une ruelle au bord du vide et des maisons adossees au mur du gradin suivant."""
    G = ((537, 83), (524, 92), (511, 101), (498, 110))
    for x, y in G: terrasse(x, -16, x+12, 36, y, MATS["ruelle"], "nes", 9, "nes")
    for x, y in G:   # la rambarde s'ouvre la ou arrive une volee ; un filet de mosaique le long de la ruelle
        for z in range(-14, 35): T[I(x+9, z)] = pid(PC)
        for z in range(-12, 34, 9): T[I(x+11, z)] = pid("o:mosaique_turquoise"); T[I(x+10, z)] = T[I(x+11, z+1)] = T[I(x+11, z-1)] = pid("o:mosaique_creme")
    volee(P(558, 74, 0, 1), 5, 9, 9); volee(P(545, 83, 22, 1), 4, 9, 9); volee(P(532, 92, -2, 1), 4, 9, 9); volee(P(519, 101, 14, 1), 4, 9, 9); volee(P(505, 110, 8, 1), 4, 8, 8)
    for x, y, z0, n in ((549, 83, 0, 5), (536, 92, 22, 4), (523, 101, -2, 4), (510, 110, 14, 4)):   # l'arrivee : on ote la rambarde
        for z in range(z0, z0+n): V[(*I(x, z), slice(y+1-Y0, y+4-Y0))] = 0
        for z in (z0-1, z0+n): p = P(x, y, z); p.set(0, 1, 0, PIL); p.set(0, 2, 0, LD)
    R1 = ((0, -15, "oriel", LOG), (0, -3, "treille", LOG), (0, 8, "boutique", PAIN), (0, 28, "petite", LOG), (1, -15, "bois", LOG), (1, 4, "petite", PEC), (1, 14, "boutique_h", HER), (1, 26, "treille", LOG), (2, -15, "petite", LOG), (2, -5, "oriel", LOG), (2, 20, "boutique", TAI), (3, -15, "boutique", POT), (3, -2, "etroite", LOG), (3, 14, "pignon", LOG), (3, 25, "bois", LOG))
    for g, z, nom, th in R1:
        x, y = G[g]; w = MODELES_[nom][0]; p = P(x+8, y, z, 1); st = MODELES_[nom]; d = min(9, st[1]); maison(p, w, d, *st[2:7], th, None, st[8], st[7]); reserve(p, w, d); r0 = np.random.default_rng(z*7+x); a0 = next((a for a in range(20) if "ely_door" in PAL[p.get(a, 1, 0)]), 3); cour_(p, w, 1, a0, r0)
    kiosque(P(512, 101, 6)); [P(x+11, y, z).libre(0, 1, 0, N_("banc_dos", "west")) for x, y in G for z in (-8, -7, 9, 10)]; [P(x+3, y, 35).libre(0, 1, 0, N_(e)) for (x, y), e in zip(G, ("trio_amphores", "caisse_fleurie", "tonneau_ferre", "amphore"))]
    for (x, y), z, e in zip(G, (-1, 0, 33, 24), ("cer_jeune",)*4): pass
    volee(P(536, 90, 39, 2), 4, 3, 2)   # vers la terrasse de la bibliotheque
def place_haute():
    """Entre le village, le pont et le palais : une place dallee, une fontaine murale, des bancs, un cerisier."""
    terrasse(474, -4, 497, 33, 118, PAV, "nesw", 8, "ne"); m = (X >= 474) & (X <= 497) & (Z >= 6) & (Z <= 33); d = np.hypot(X-485, Z-19); T[m & (np.abs(d-9) < .6)] = pid("o:mosaique_creme"); T[m & (np.abs(d-7-1.2*np.cos(6*np.arctan2(Z-19, X-485))) < .9)] = pid("o:mosaique_turquoise")
    [V.__setitem__((*I(497, z), slice(119-Y0, 122-Y0)), 0) for z in range(8, 12)]; arbre_place(485, 19, 118, "cer_grand"); s_the(P(495, 118, 22, 0)) if 0 else None; s_etal(P(476, 118, 8, 3)) if 0 else None; s_fontaine(P(475, 118, 24, 3)) if 0 else None
    for x, z, e, f in ((494, 30, "statue_assise", "west"), (476, 31, "grand_brasero", "east"), (494, 14, "trio_amphores", "west"), (476, 9, "caisse_fleurie", "east"), (492, 31, "banc_dos", "north"), (491, 31, "banc_dos", "north")): P(x, 118, z).libre(0, 1, 0, N_(e, f))
    volee(P(486, 118, 34), 7, 6, 6)
def mur_arcs(p, a1, b1, h, sauf=(-9, -9), f="east", pas=8):
    """Un mur de soutenement habille d'arcs en relief, de bannieres et de verdure."""
    q = F(p, f, 0, 0, a1, b1); L = (b1 if f in ("east", "west") else a1)+1; n = (L-2)//pas; d = cintre(pas-2); o = (L-n*pas)//2
    for j in range(n):
        a = o+j*pas
        if a < sauf[1] and a+pas > sauf[0]: continue
        for i in range(pas):
            g = q.h(a+i, -1); bas = max(-h, g+1)
            if g > -4: continue
            q.box(a+i, bas, -1, a+i, -1, -1, PC)
            if 0 < i < pas-1: q.box(a+i, bas, -1, a+i, -3-d[i-1], -1, "air"); q.box(a+i, bas, 0, a+i, -3-d[i-1], 0, "o:falaise_claire" if (a+i) % 3 else RM)
            else: q.set(a+i, bas, -1, MO); q.set(a+i, -3, -1, MO)
        q.h(a+3, -1) <= -4 and (q.libre(a+pas//2-1, -1, -2, N_("clef_voute")), j % 2 == 0 and banniere(q, a+pas//2-1, -4)); verdure(q, a, a+pas-1, 0, .6, 5, .6)
def palais_():
    terrasse(430, 38, 481, 102, 132, PAV, "nes", 8, "nes"); parterre_palais(); [V.__setitem__((*I(x, 40), slice(125-Y0, 128-Y0)), 0) for x in range(486, 493)]
    for z in range(66, 75): V[(*I(481, z), slice(133-Y0, 136-Y0))] = 0
    volee(E_(489, 124, 74), 9, 8, 8); palais(E_(473, 132, 101)); m = (X >= 474) & (X <= 480) & (Z >= 40) & (Z <= 100); T[m & (np.abs(Z-70) % 12 < 1)] = pid("o:mosaique_turquoise"); [P(478, 132, z).libre(0, 1, 0, N_(e, "east")) for z, e in ((60, "grand_brasero"), (80, "grand_brasero"), (52, "statue_assise"), (88, "statue_assise"), (45, "buisson_rose"), (95, "buisson_rose"))]
def mont():
    """L'observatoire, son aile de lecture, et les deux volees qui y montent depuis le pont."""
    terrasse(477, -72, 491, -49, 118, PAV, "nesw", 7, "ne"); plat(420, -94, 448, -75, 140, PAV, RG, 3); observatoire(); plat(462, -72, 465, -66, 129, PAV, RG, 2); plat(446, -72, 450, -66, 140, PAV, RG, 2)
    volee(P(476, 118, -71, 1), 4, 11, 11); volee(P(461, 129, -71, 1), 4, 11, 11); [V.__setitem__((*I(477, z), slice(119-Y0, 122-Y0)), 0) for z in range(-71, -67)]; rail(P(462, 129, -72), 0, 0, 3, 0, 1, 3, True, 1); rail(P(462, 129, -66), 0, 0, 3, 0, 1, 3, True, 1)
    st = MODELES_["basse"]; q = P(444, 140, -91, 1); maison(q, *st[:7], LIB, None, st[8], st[7]); reserve(q, st[0]+4, st[1]); arbre_ici("pin_compact" if "pin_compact" in MODELES else "era_jeune", 426, -79); [P(447, 140, z).libre(0, 1, 0, N_(e, "east")) for z, e in ((-76, "grand_brasero"), (-92, "statue_assise"))]
def cour_palais():
    """Derriere le palais : une cour-jardin, un etang, des haies, un kiosque et des cerisiers."""
    for x in range(432, 443):
        for z in range(41, 100): T[I(x, z)] = pid("o:gazon_frais" if rnd[I(x, z)] < .7 else "o:mousse_sol")
    for z in (52, 70, 88):
        for x in range(430, 446): T[I(x, z)] = T[I(x, z+1)] = pid("o:pave_clair")
    etang(437, 61, 5, 6.4); kiosque(P(434, 132, 76)); jardin_sec(433, 91, 441, 98); parterre(434, 42, 440, 49); arbre_ici("cer_vase", 434, 57); arbre_ici("cer_grand", 437, 86) if 0 else arbre_ici("cer_vase", 441, 86); arbre_ici("era_jeune", 440, 54)
    for z in range(40, 101):
        i, k = I(443, z); z % 18 not in (16, 17, 0) and V[i, k, 133-Y0] <= 1 and V.__setitem__((i, k, 133-Y0), pid("o:haie_ely"))
    [P(444, 132, z).libre(0, 1, 0, N_("banc_dos", "west")) for z in (62, 63, 79, 80)]
def parc():
    """La rue du parc, entre la place et la riviere : des maisons a jardin au pied de la terrasse."""
    A = Rue([(604, 8), (598, -4), (597, -22), (600, -40), (608, -56), (617, -63)], 2.6, "pave", niv=((0, 67), (5, 66))); borde(A, ("treille", "pignon", "croupe", "oriel", "petite", "villa", "basse", "bois"), 8, themes=(LOG, LOG, THE, LOG, LOG, AUB))
def nord():
    """Le quartier marchand : un pont sur la riviere, la place du marche et ses etals, quatre rues, le temple sur sa terrasse, l'aqueduc."""
    y = 67; ronde(634, -128, 17, y); r1 = Rue([(632, -64), (633, -74), (633, -78)], 3, niv=((0, 66), (2, 67))); r2 = Rue([(633, -96), (633, -104), (634, -112)], 3, niv=((0, 67), (2, 68))); pont_rue(633, -78, -96, 66)
    A = Rue([(634, -143), (636, -160), (642, -178), (640, -198)], 3, niv=((0, 68),)); B = Rue([(651, -128), (664, -131), (676, -138)], 2.6, niv=((0, 68),)); C = Rue([(617, -128), (606, -131), (601, -133)], 3, niv=((0, 68),)); D = Rue([(622, -140), (612, -152), (606, -168), (612, -184), (638, -190)], 2.2, "ruelle", niv=((0, 68),)); E = Rue([(646, -116), (656, -108), (668, -112)], 2.2, "ruelle", niv=((0, 68),))
    F_ = Rue([(642, -178), (654, -180), (668, -176), (678, -164), (680, -150), (676, -138)], 2.2, "ruelle")
    aqueduc(584, 676, -172, 88); q_ = (slice(580-X0, 681-X0), slice(-176-Z0, -167-Z0)); u_ = USED[q_].copy(); USED[q_] = True   # les maisons laissent passer l'aqueduc
    # autour de la place
    for x, z, rot, nom, th in ((612, -108, 2, "halle", ENT), (650, -147, 0, "boutique_t", TAI)): pass
    borde(A, ("boutique", "boutique_z", "arcades", "boutique_t", "oriel", "villa"), 3, themes=(PAIN, FOR, RES, TAI)); borde(B, ("boutique_h", "halle", "treille"), 3, themes=(HER, ENT)); borde(E, ("boutique", "petite"), 3, themes=(PEC, PEC)); borde(C, ("boutique_t",), 0, themes=(POT,), cotes=(1,)); borde(D, ("etroite", "bois", "petite", "haute", "treille", "basse", "pignon", "croupe"), 6, themes=(LOG, LOG, LOG, EQU))
    borde(F_, ("mas", "pignon", "treille", "croupe", "petite", "oriel", "etroite", "bois", "basse"), 5, themes=(LOG, LOG, LOG, LIB))
    borde(r2, ("boutique_h", "croupe"), 0, themes=(BOU, THE)); 
    for t, e in ((.5, 0), (1.6, 1), (2.5, 2), (3.9, 3), (5.3, 4)): x, z = 634+12*np.cos(t), -128+12*np.sin(t); etal_marche(int(round(x)), int(round(z)), y, e)
    # le temple et son escalier
    terrasse(556, -152, 586, -114, 86, PAV, "nes", 7, "nes"); [V.__setitem__((*I(586, z), slice(87-Y0, 90-Y0)), 0) for z in range(-137, -128)]; temple(P(581, 86, -144, 1), 23, 17); v = volee(P(600, 68, -137, 1), 9, 14, 18) if 0 else None
    volee(P(600, int(RL[I(602, -133)])-1 if RL[I(602, -133)] else 68, -137, 1), 9, 14, 86-(int(RL[I(602, -133)])-1 if RL[I(602, -133)] else 68)); [arbre_ici(n, x, z) for n, x, z in (("cer_vase", 582, -118), ("cyp_haut" if "cyp_haut" in MODELES else "era_jeune", 582, -149))]
    USED[q_] = u_ | (V[q_][..., 66-Y0:72-Y0] > 1).any(2)
def etal_marche(x, z, y, k):
    """Un etal du marche, tourne vers le centre de la place."""
    a, b = 634-x, -128-z; r = (1 if a > 0 else 3) if abs(a) > abs(b) else (2 if b > 0 else 0); B_ = ((N_("presentoir_pomme"), N_("presentoir_citron"), N_("presentoir_legume")), (N_("etal_poissons"),), (N_("presentoir_pain"), N_("caisse_fleurie")), (N_("amphore"), N_("vase_cerisier"), N_("jarre")), (N_("pot_fleuri"), N_("caisse_fleurie")))[k]; p = P(x, y, z, r).sub(-2, 0, 0); etal_ely(p, ("turquoise", "rose")[k % 2], B_)
def pont_rue(x, z0, z1, y, w=6):
    """Un pont de pierre a dos d'ane pour une rue, de z0 (sud) a z1 (nord) ; une arche, des parapets, des lanternes."""
    p = P(x+w//2, y, z0, 2); L = z0-z1+1
    for b in range(L):
        k = min(b, L-1-b); h = min(k*.5, 3); hh = int(np.ceil(h)); r = L/2-3; u = abs(b+.5-L/2); arc = int(np.floor(-5.5+np.sqrt(max(0, r*r-u*u))*.86)) if u < r else -99
        for a in range(-1, w+1):
            X_, Z_ = p.at(a, b); i, j = I(X_, Z_); g = int(H[i, j])-y; base = max(g+1, arc+1) if arc > -99 else min(g+1, -3); p.box(a, max(-12, base), b, a, hh-1, b, PC); bord = a in (-1, w); p.box(a, hh+1, b, a, hh+6, b, "air"); st = h % 1 > 0
            if bord: p.set(a, hh, b, PC); p.set(a, hh+1, b, PC if k % 6 == 0 else "o:pierre_creme"); k % 6 == 0 and (p.set(a, hh+2, b, PIL), p.set(a, hh+3, b, LD)); k % 6 and p.set(a, hh+2, b, dal(MO))
            else: p.set(a, hh, b, dal("o:pave_clair" if a in (0, w-1) else "o:pave_gris") if st else ("o:pave_clair" if a in (0, w-1) else PD))
            USED[i, j] = True
        for a in (-2, w+1): b % 2 == 0 and k > 3 and p.libre(a, hh-1, b, N_("console_pierre", "east" if a < 0 else "west")) if 0 else None
    for f in ("east", "west"): q = F(p, f, -1, 0, w, L-1); verdure(q, 2, L-3, 1, .5, 4, .5, b=-1); q.libre(L//2, int(-5.5+r*.86), -1, N_("clef_voute"))
def port():
    """Le quai, ses entrepots, la capitainerie, la criee, la grue, trois pontons, le phare au bout de la digue, le chantier naval."""
    y = 65; s = (slice(651-X0, 760-X0), slice(58-Z0, 176-Z0)); e_ = np.minimum(np.minimum(Z[s]-58, 176-Z[s]), 760-X[s])+4*noise(X[s]/15, Z[s]/15, 6); prof = 57-(X[s]-651)*.07+1.4*noise(X[s]/9, Z[s]/9, 5)+12*(1-smooth(e_/22)); q = (Z[s] < 142) | (X[s] > 662); H[s] = np.where(q, np.minimum(H[s], prof), H[s]).astype(np.int16); q = H[s] < 62; V[s][q] = 0; WL[s][q] = 0; T[s][q] = pid("o:sable_ely"); DEMI[s] = False
    plat(614, 64, 650, 140, y, MATS["pave"], RG, 4)
    for z in range(64, 141):
        for yy in range(54, 66): V[650-X0, z-Z0, yy-Y0] = pid(PC if z % 9 == 0 or yy == 65 else (RG, "o:falaise_claire", RG, RM)[int(R.integers(4))])
        T[I(642, z)] = pid(PC); z % 7 == 0 and [T.__setitem__(I(646+a, z+b), pid("o:mosaique_turquoise" if a == b == 0 else "o:mosaique_creme")) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
        P(650, y, z).libre(0, 1, 0, N_("borne_amarrage") if z % 6 == 0 else N_("cordage", "east")) if not any(abs(z-c) <= 2 for c in (78, 102, 126)) and z < 136 else None
    RUE[614-X0:651-X0, 64-Z0:141-Z0] = True; RL[614-X0:651-X0, 64-Z0:141-Z0] = 66
    [embarcadere(651, 651+l, z) for z, l in ((78, 24), (102, 34), (126, 22))]; pavillon_ponton(P(681, y, 111)) if 0 else None
    for x, z, r, v in ((664, 88, 0, "blanche"), (668, 112, 0, "rose"), (694, 98, 0, "blanche"), (664, 128, 0, "blanche")): bateau(x, z-8, r, 17, v)
    for x, z, r in ((655, 74, 0), (655, 83, 1), (656, 107, 0), (655, 131, 2), (683, 86, 1), (690, 120, 2)): barque(x, z, r)
    jetee(651, 706, 136, 140); phare(P(709, 65, 138, 1)); [V.__setitem__((*I(x, z), slice(int(H[I(x, z)])+1-Y0, 65-Y0)), pid(RG if rnd[I(x, z)] < .6 else RM)) for x in range(703, 716) for z in range(131, 146) if np.hypot(x-709, z-138) < 6.8]; [V.__setitem__((*I(x, z), 65-Y0), pid(PD)) for x in range(702, 716) for z in range(131, 146) if np.hypot(x-709, z-138) < 6.4 and V[(*I(x, z), 65-Y0)] <= 1]
    # la rangee du quai, face a la mer : b = 0 a x = 640
    def facade(z, nom, th, x=640): st = MODELES_[nom]; p = P(x, y, z, 1); maison(p, *st[:7], th, None, st[8], st[7]); reserve(p, st[0], st[1]); a0 = next((a for a in range(20) if "ely_door" in PAL[p.get(a, 1, 0)] or "ely_door" in PAL[p.get(a, 1, 3)]), 3); cour_(p, st[0], 1, a0, np.random.default_rng(z))
    facade(66, "boutique", PEC); facade(80, "arcades", ENT); facade(95, "tour", CAP); facade(112, "halle", ENT); facade(128, "bois", PEC)
    for z, nom, th in ((66, "petite", LOG), (77, "treille", LOG), (89, "oriel", LOG), (102, "arcades", RES), (117, "croupe", AUB), (130, "petite", LOG)):   # la rue de derriere, dos a dos
        st = MODELES_[nom]; w = st[0]; p = P(617, y, z+w-1, 3) if 0 else P(624, y, z, 1); maison(p, *st[:7], th, None, st[8], st[7]); reserve(p, st[0], st[1]); a0 = next((a for a in range(20) if "ely_door" in PAL[p.get(a, 1, 0)] or "ely_door" in PAL[p.get(a, 1, 3)]), 3); cour_(p, w, 1, a0, np.random.default_rng(z+1))
    grue_port(P(646, y, 90, 1)); echoppe(P(645, y, 70, 1), "poisson"); echoppe(P(645, y, 116, 1), "peche"); sechoir(P(647, y, 107, 1)); s_puits(P(626, y, 94))
    for x, z, e in ((648, 86, "caisse_croix"), (648, 87, "caisse_croix"), (649, 86, "tonneau_ferre"), (648, 97, "tonneau_ferre"), (648, 98, "rouleau_corde"), (649, 97, "carton_blanc"), (648, 121, "caisse_croix"), (648, 122, "tonneau_ferre"), (643, 110, "boite_lettres"), (648, 130, "caisse_croix"), (649, 130, "tonneau_ferre")): P(x, y, z).libre(0, 1, 0, N_(e, "east"))
    P(648, y, 86).set(0, 2, 0, N_("caisse_croix")); P(648, y, 121).set(0, 2, 0, N_("panier_osier"))
    for z in (75, 93, 111, 127): potence(None, 643, z, "east"); 
    for z in (74, 100, 128): potence(None, 627, z, "west")
    assise(P(640, 64, 150), -10, -2, 18, 24, "o:sable_ely") if 0 else None
def sud():
    """Le faubourg : la rue qui va de la place au theatre, ses ruelles et ses jardins ; elle longe le port."""
    theatre(); A = Rue([(618, 40), (617, 48), (613, 60), (606, 74), (604, 96), (606, 118), (610, 130), (620, 142), (630, 150), (632, 161)], 3, niv=((0, 67), (9, 71)))
    borde(A, ("croupe", "boutique", "villa", "pignon", "arcades", "etroite", "basse", "boutique_z", "oriel", "haute", "tour", "treille", "bois"), 14, themes=(LOG, POT, AUB, LOG, THE, LOG, LOG, LIB, LOG, EQU))
    B = Rue([(604, 88), (594, 94), (586, 104), (582, 118), (590, 128), (608, 128)], 2.1, "ruelle"); borde(B, ("petite", "treille", "bois", "pignon", "petite", "oriel", "basse"), 8)
    C = Rue([(607, 70), (613, 70)], 2.4, bord=False, lampes=0); C2 = Rue([(606, 112), (613, 112)], 2.4, bord=False, lampes=0)
def batir_ville():
    if X0 <= 400 and X0+N >= 780 and Z0 <= -230 and Z0+N >= 210: batir_cite(); village(); place_haute(); pont_aux_tours(); palais_(); cour_palais(); mont(); parc(); nord(); port(); sud()
    if N > 1000 or X0 <= 400 and X0+N >= 780 and Z0 <= -230: embellir(); jardins()
    hameaux()
    for v, n in {"grass_block": "o:gazon_frais", "moss_block": "o:mousse_sol", "gravel": "o:gravier_ely", "sand": "o:sable_ely"}.items(): T[T == pid(v)] = pid(n)
    DEMI[USED & ~RUE & ~PAS] = False; from sentiers import SENTIER; SENTIER[RUE | PAS] = True
    print("ville :", dict(INT.STATS), "rues", len(RUES), "portes", len(PORTES)); from moteur import PAL as L_; print("blocs inconnus", [n for n in L_ if n[:2] == "o:" and not os.path.exists(f"src/main/resources/assets/onepiecemod/blockstates/{n[2:].split('[')[0]}.json")])
