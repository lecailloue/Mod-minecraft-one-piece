"""Les maisons d'Elyshimasi : un patron (murs, etages, toit, portes, avancees) et une vingtaine de modeles, tous habitables et meubles.
La facade regarde -b ; le sol est a y = 0, chaque etage fait cinq blocs."""
from cite import *
CR, CC, FG, FT, FV = "o:crepi_blanc", "o:crepi_creme", "o:frise_grecque", "o:frise_turquoise", "o:frise_vagues"
# ------------------------------------------------------------------ les interieurs des metiers
def pot_(t, *n): [t.mur(un, 1, 1, 1, N_(e)) for e in n]
def e_forge(t): t.mur(foyer3, 3, 1, 3); t.centre(un, 1, 1, "anvil[facing=east]"); [t.mur(un, 1, 1, 1, e) for e in ("blast_furnace[facing=north,lit=true]", "smithing_table", "water_cauldron[level=3]", "anvil[facing=north]", "grindstone[face=floor,facing=north]")]; [t.mur(un, 1, 1, 2, N_("armure")) for _ in range(2)]; t.mur(rayon, 2, 1, 3, 2, "colis"); [t.paroi(3, N_(e)) for e in ("tenture_epees", "cadre_hache")]; t.mur(tonneaux, 2, 1, 2); deco_ely(t, 1)
def e_boulanger(t): t.mur(foyer3, 3, 1, 3, True); t.centre(comptoir, 4, 1, 4, ("plateau_pain", "cake[bites=0]", "plateau_pain", "balance")) or t.centre(comptoir, 3, 1, 3, ("plateau_pain", "cake[bites=0]", "balance")); [t.mur(rayon, 2, 1, 3, 2, "pain") for _ in range(2)]; t.mur(presentoirs, 2, 1, 1, 2, "pain"); t.mur(un, 1, 1, 1, "o:sac"); t.mur(un, 1, 1, 1, "o:sac"); pot_(t, "panier_ble", "tonneau_ferre"); tap(t, 4, 3, "rose"); deco_ely(t, 1)
def e_potier(t): [t.mur(rayon, 2, 1, 3, 2, "pots") for _ in range(3)]; t.centre(tablee, 2, 3, 2) or t.centre(petite_table, 1, 3); pot_(t, "amphore", "jarre", "trio_amphores", "vase_cerisier", "amphore"); t.mur(un, 1, 1, 1, "blast_furnace[facing=north,lit=true]"); t.mur(comptoir, 3, 1, 1, 3, ("vase_cerisier", None, "balance")); tap(t, 4, 3); deco_ely(t, 1)
def e_herbo(t): t.mur(chaudron, 2, 1, 2); [t.mur(rayon, 2, 1, 3, 2, k) for k in ("potions", "potions", ("pots", "potions"))]; t.centre(comptoir, 3, 1, 3, ("balance", "livre_ouvert", "vase_cerisier")); [t.paroi(3, N_("herbes")) for _ in range(3)]; pot_(t, "pot_fleuri", "panier_osier", "caisse_fleurie"); tap(t, 5, 3); deco_ely(t, 1)
def e_tailleur(t): [t.mur(un, 1, 1, 2, N_("mannequin")) for _ in range(3)]; [t.mur(un, 1, 1, 2, N_("metier")) for _ in range(2)]; t.mur(rayon, 3, 1, 3, 3, "tissus") or t.mur(rayon, 2, 1, 3, 2, "tissus"); t.centre(comptoir, 3, 1, 3, ("pile_linge", None, "rouleaux")); t.mur(penderie_, 1, 1, 2); tap(t, 5, 3, "rose"); deco_ely(t, 2)
def penderie_(q): q.set(0, 1, 0, N_("penderie"))
def e_equipement(t): [t.mur(un, 1, 1, 2, N_("armure")) for _ in range(3)]; t.centre(comptoir, 3, 1, 3, ("balance", "carte_posee", None)); [t.mur(rayon, 2, 1, 3, 2, "colis") for _ in range(2)]; [t.paroi(3, N_(e)) for e in ("cadre_hache", "tenture_epees", "cadre_hache")]; t.mur(tonneaux, 2, 1, 2); t.mur(coffre); t.mur(un, 1, 1, 1, N_("rouleau_corde")); tap(t, 4, 3); deco_ely(t, 1)
def e_capitaine(t): t.centre(grande_carte, 2, 2, 2); t.mur(secretaire, 2, 2); [t.mur(bibli, 2, 1, 3, 2) for _ in range(2)]; t.mur(un, 1, 1, 1, N_("commode"), N_("globe")); t.mur(un, 1, 1, 1, N_("telescope")); t.mur(un, 1, 1, 1, N_("sphere_armillaire")); [t.paroi(3, N_(e)) for e in ("carte_g", "carte_d", "tenture_ancre", "tableau_marine")]; t.mur(coffre); tap(t, 5, 4); deco_ely(t, 1)
def e_entrepot(t): [t.mur(pile, 2, 1, 3, 2, 3) for _ in range(4)]; [t.mur(tonneaux, 3, 1, 2, 3) for _ in range(2)]; [t.centre(un, 1, 1, N_("caisse_croix"), N_("caisse_croix")) for _ in range(3)]; [t.centre(un, 1, 1, N_(e)) for e in ("tonneau_ferre", "rouleau_corde", "tonneau_ferre", "carton_blanc")]; t.paroi(3, "o:filet[facing=north]"); t.lanternes()
def e_restaurant(t): t.mur(cuisine, 4, 1, 3, 4); t.mur(foyer3, 3, 1, 3); t.mur(comptoir, 3, 1, 1, 3, ("theiere", "chopes", None)); [t.centre(tablee, 2, 3, 2) for _ in range(4)]; t.mur(rayon, 2, 1, 3, 2, ("pain", "pots")); pot_(t, "pot_fleuri", "amphore"); tap(t, 5, 3, "rose"); deco_ely(t, 3)
def e_libraire(t): [t.mur(bibli, 2, 1, 3, 2) for _ in range(5)]; t.mur(secretaire, 2, 2); [t.mur(lecture, 2, 1) for _ in range(2)]; t.centre(un, 1, 1, N_("table_basse_the")); t.mur(un, 1, 1, 1, N_("commode"), N_("globe")); tap(t, 5, 4); deco_ely(t, 2)
ELY2 = ELY+((e_forge, nuit(), "epee"), (e_boulanger, nuit(), "pain"), (e_potier, nuit(), "chope"), (e_herbo, nuit(), "fleur"), (e_tailleur, nuit(), None), (e_equipement, nuit(), "epee"), (e_capitaine, nuit(lambda t: t.mur(secretaire, 2, 2)), "ancre"), (e_entrepot, nuit(), "ancre"), (e_restaurant, nuit(LITS), "chope"), (e_libraire, nuit(lambda t: t.mur(lecture, 2, 1)), "livre"))
AUB, BOU, THE, PEC, LOG, FOR, PAIN, POT, HER, TAI, EQU, CAP, ENT, RES, LIB = range(15)
def meub(p, bas, etages, theme, zone):
    """Comme meubler_ : on recommence avec une autre graine tant que l'escalier ne trouve pas sa place."""
    q = p.rect(*zone); V0 = V[q].copy(); st = dict(INT.STATS); e0 = R.bit_generator.state
    for essai in range(18):
        R.bit_generator.state = np.random.default_rng(abs(p.x*31+p.z)*100+essai).bit_generator.state; V[q] = V0; INT.STATS.clear(); INT.STATS.update(st); INT.meubler(p, set(bas), [(y, set(c)) for y, c in etages], ELY2, sol="o:dallage_clair", h=5, theme=theme)
        if INT.STATS.get("sans escalier", 0) == st.get("sans escalier", 0): return True
    print("   pas d'escalier", p.x, p.z); return False
# ------------------------------------------------------------------ les morceaux
def porte_s(p, n, a, style="arc", y=1):
    """La porte d'entree a deux battants, dans le mur du crayon n ; a : le battant de gauche."""
    n.box(a, y, 0, a+1, y+2, 0, "air"); [n.set(a+i, y+j, 0, f"o:ely_door[facing=south,half={k},hinge={h_},open=false]") for i, h_ in ((0, "left"), (1, "right")) for j, k in ((0, "lower"), (1, "upper"))]; n.box(a, y+2, 0, a+1, y+2, 0, CRO); n.box(a-1, y, 0, a-1, y+2, 0, "dark_oak_planks"); n.box(a+2, y, 0, a+2, y+2, 0, "dark_oak_planks")
    if style == "bois":   # un cadre de poutres et un petit auvent de tuiles
        [n.box(i, y, -1, i, y+2, -1, f"{POU}[axis=y]") for i in (a-1, a+2)]; n.box(a-2, y+3, -1, a+3, y+3, -1, f"{POU}[axis=x]"); [n.libre(i, y+4, -1, esc(TT, "south")) for i in range(a-2, a+4)]; [n.libre(i, y+3, -2, esc(TT, "south")) for i in range(a-2, a+4)]
    elif style == "porche":   # deux colonnes et un fronton de tuiles
        for i in (a-2, a+3): n.box(i, y, -3, i, y+2, -3, COL); n.set(i, y, -3, MO); n.set(i, y+3, -3, PC); n.box(i, y+3, -2, i, y+3, -1, f"{POU}[axis=z]")
        n.box(a-2, y+3, -3, a+3, y+3, -3, PC); deux_pans(n, a-2, -3, a+3, -1, y+3, "z", 1, False); [n.box(i, y+4, -3, i, y+3+min(i-a+2, a+3-i), -3, CR) for i in range(a-1, a+3)]; n.libre(a, y+3, -2, LPD); [n.libre(i, y, -1, N_("caisse_fleurie")) for i in (a-2, a+3)]
    else:   # des montants de pierre, un linteau moulure et sa clef
        for i in (a-1, a+2): n.box(i, y, -1, i, y+2, -1, PC); n.set(i, y, -1, MO); n.set(i, y+2, -1, esc(PC, "west" if i < a else "east", True)) if 0 else None
        n.box(a-1, y+3, -1, a+2, y+3, -1, PC); n.set(a, y+2, -1, esc(PC, "west", True)); n.set(a+1, y+2, -1, esc(PC, "east", True)); [n.libre(i, y+4, -1, dal(MO)) for i in range(a-1, a+3)]
    n.libre(a-2, y+2, -1, LM); style == "arc" and n.libre(a+3, y+2, -1, LM)
def encorb(q, a, y, l=3, h=3):
    """Une fenetre en avancee : caisson de bois, vitrage sur trois cotes, petit toit de tuiles, consoles de pierre en gradins."""
    a0, a1 = a-l//2, a+l//2; q.box(a0, y+1, 0, a1, y+h-1, 0, "air"); q.box(a0-1, y, -1, a1+1, y, -1, "dark_oak_planks"); [q.box(i, y+1, -1, i, y+h-1, -1, f"{POU}[axis=y]") for i in (a0-1, a1+1)]; q.box(a0, y+1, -1, a1, y+h-1, -1, CRO); q.box(a0-1, y+h, -1, a1+1, y+h, -1, "dark_oak_planks")
    [q.libre(i, y+h+1, -1, esc(TT, "south")) for i in range(a0-1, a1+2)]; [q.libre(i, y+h, -2, esc(TT, "south")) for i in range(a0-2, a1+3)]; [q.libre(i, y, -2, N_("jardiniere_rose")) for i in range(a0, a1+1)]; q.set(a0-1, y-1, -1, esc(PC, "east", True)); q.set(a1+1, y-1, -1, esc(PC, "west", True)); [q.set(i, y-1, -1, PC) for i in range(a0, a1+1)]; q.libre(a, y-2, -1, esc(PC, "south", True))
def balcon(q, a, y, l=5):
    """Un balcon de pierre sur consoles en gradins, sa porte et ses bacs."""
    a0, a1 = a-l//2, a+l//2; q.box(a0, y, -2, a1, y, -1, PC); q.box(a0, y, -2, a1, y, -2, MO); [q.libre(i, y-1, -1, esc(PC, "south", True)) for i in range(a0, a1+1)]; [q.libre(i, y-2, -1, N_("console_pierre")) for i in (a0+1, a1-1)]
    q.box(a0, y+1, -2, a1, y+1, -2, RAM); [(q.set(i, y+1, -1, N_("rambarde", "east")), q.set(i, y+1, -2, PIL), q.set(i, y+2, -2, LD)) for i in (a0, a1)]; q.box(a0+1, y+1, -1, a1-1, y+3, -1, "air")
    q.box(a, y+1, 0, a, y+2, 0, "air"); q.set(a, y+1, 0, "dark_oak_door[facing=south,half=lower,hinge=left,open=false]"); q.set(a, y+2, 0, "dark_oak_door[facing=south,half=upper,hinge=left,open=false]"); [q.box(i, y+1, 0, i, y+2, 0, CRO) for i in (a-1, a+1)]; q.libre(a, y+3, -1, dal(MO, True)); [q.libre(i, y+1, -1, N_("caisse_fleurie")) for i in (a0+1, a1-1) if abs(i-a) > 0 and l > 3]
def cheminee_mur(q, a, h):
    """La cheminee de pierre, plaquee au mur : large en bas, etroite en haut."""
    q.box(a-1, 1, -1, a+1, 4, -1, PC); q.box(a-1, 1, -1, a+1, 1, -1, RG); q.set(a, 3, -2, LM); q.set(a-1, 5, -1, esc(PC, "east")); q.set(a+1, 5, -1, esc(PC, "west")); q.box(a, 5, -1, a, h, -1, PC); q.set(a, h//2+2, -1, MO); q.set(a, h, -1, MO); q.set(a, h+1, -1, "o:tuile_rouge"); q.set(a, h+2, -1, dal("o:tuile_rouge"))
def store(n, a0, a1, y=5):
    """Un store raye sur deux rangs, tenu par des poteaux."""
    for a in range(a0, a1+1): n.set(a, y, -1, N_("store_raye")); n.set(a, y-1, -2, N_("store_raye"))
def appentis_(p, a0, b0, b1, w=4, bois=True):
    """Un appentis de bois contre le mur de droite : a0 est la premiere colonne dehors."""
    p.sol(a0, b0, a0+w-1, b1, PD, RG); p.box(a0, 1, b0, a0+w-1, 4, b1, "air")
    for i in range(w): p.box(a0+i, 5-i//2, b0-1, a0+i, 5-i//2, b1+1, dal(TT, i % 2 == 0)) if 0 else p.box(a0+i, 4-i//2+(i % 2 == 0)*0, b0-1, a0+i, 4-i//2, b1+1, dal(TT, i % 2 == 0))
    for b in range(b0, b1+1, max(3, (b1-b0)//2)): p.box(a0+w-1, 1, b, a0+w-1, 3-(w > 4), b, f"{POU}[axis=y]")
    for i, e in enumerate(("caisse_croix", "tonneau_ferre", "tonneau_ferre", "panier_osier", "caisse_croix", "rouleau_corde", "trio_amphores")): b = b0+i; b <= b1 and i != 3 and (p.libre(a0, 1, b, N_(e, "east")), e == "caisse_croix" and p.libre(a0, 2, b, N_("panier_osier" if i else "caisse_croix", "east")))
    p.libre(a0+1, 3, b0+1, LPD); [p.libre(a0+w-2, 1, b, "o:sac") for b in (b1,)]
def tourelle_(p, a, b, h, cotes=("north", "east", "south", "west")):
    """Une tourelle carree de six blocs a l'angle du corps : une piece par etage, une galerie de baies en haut."""
    p.sol(a, b, a+5, b+5, None, RG); p.box(a, 1, b, a+5, h, b+5, PC); p.box(a+1, 1, b+1, a+4, h-1, b+4, "air"); p.murs(a, 1, b, a+5, 1, b+5, RG); p.box(a, 0, b, a+5, 0, b+5, "o:dallage_clair")
    for y in range(5, h-3, 5): p.box(a+1, y, b+1, a+4, y, b+4, "spruce_planks")
    for f in cotes:
        q = F(p, f, a, b, a+5, b+5); [pilastre(q, i, 1, h-1) for i in (0, 5)]; q.box(1, h-4, 0, 4, h-2, 0, CRO); corniche(q, -1, 6, h-5); corniche(q, -1, 6, h)
        for y in range(2, h-6, 5): fenetre(q, 2, y, 2, 2, bac=f == cotes[0])
    croupe(p, a, b, a+5, b+5, h+1, 1)
def cour_(p, w, av, da, r):
    """Le devant de la maison : pots, bancs, amphores et haies de part et d'autre du pas de la porte."""
    lib = [a for a in range(0, w) if not da-2 <= a <= da+3]; r.shuffle(lib)
    for a, e in zip(lib, ("caisse_fleurie", "trio_amphores", "buisson_rose", "tonneau_ferre", "pot_fleuri", "buisson_ely", "amphore", "panier_osier")): r.random() < .8 and p.get(a, 0, -1) is not None and p.libre(a, 1, -1, N_(e))
    if av >= 3:
        for a in range(-1, w+1):
            if not da-2 <= a <= da+3: p.libre(a, 1, -av+1, "o:haie_ely") if r.random() < .82 else p.libre(a, 1, -av+1, N_("buisson_rose"))
        for a in (da-1, da+2): p.libre(a, 1, -av+1, PIL); p.get(a, 1, -av+1) and p.libre(a, 2, -av+1, LD)
        i = [a for a in lib if a+1 in lib and a+1 < w]; i and [p.libre(i[0]+k, 1, -1, N_("banc_dos", "north")) for k in (0, 1)]
# ------------------------------------------------------------------ le patron
def maison(p, w=11, d=9, fl=2, bas="creme", haut="bois", toit="x", pignon="pierre", theme=LOG, da=None, opt=(), porte_="arc", av=1, enseigne=None):
    """bas/haut : creme, granit, crepi, bois ; toit : x (faitage le long de la rue), z (pignon sur rue), croupe ; pignon : pierre (a gradins) ou bois.
    opt : boutique, arcade, avance, balcon, oriel, oriel_cote, cheminee, lucarne, tourelle, appentis, treille, grande_baie, banniere, verdure."""
    O = set(opt); h = 5*fl; r = np.random.default_rng(abs(p.x*73+p.z*19)+7); u = -1 if "avance" in O and fl > 1 else 0; g0 = 3 if "arcade" in O else 0; p.sol(0, 0, w-1, d-1, None, RG); p.box(0, 1, u, w-1, h+3, d-1, "air"); p.box(0, 0, 0, w-1, 0, d-1, PD)
    if da is None: da = {"boutique": 2, "arcade": w//2-1, "tourelle": 2}.get(next((o for o in ("boutique", "arcade", "tourelle") if o in O), ""), w//2-1 if "grande_baie" in O or porte_ == "porche" else (2 if w < 11 else int(r.integers(2, w-4))))
    mats = {"creme": PC, "granit": RG, "crepi": CR, "bois": CR}; W4 = murs4(p, 0, 0, w-1, d-1); n = W4[0][0]
    # le rez-de-chaussee
    p.murs(0, 1, 0, w-1, 4, d-1, mats[bas]); p.murs(0, 1, 0, w-1, 1, d-1, RG)
    for q, L in W4:
        if bas == "bois": colombage(q, L, 1, 4, 99)
        else: [pilastre(q, a, 1, 4) for a in (0, L-1)]
        q.box(0, 5, 0, L-1, 5, 0, FG if bas == "creme" else FT if bas == "crepi" else MO if bas == "granit" else f"{POU}[axis=x]")
    # les etages
    for k in range(1, fl):
        y = 5*k; p.box(0, y+1, u, w-1, y+4, d-1, "air"); H4 = murs4(p, 0, u, w-1, d-1); p.box(1, y, u+1, w-2, y, d-2, "spruce_planks")
        if haut == "bois":
            for q, L in H4: colombage(q, L, y+1, y+5 if k == fl-1 else y+4, 99); k < fl-1 and q.box(0, y+5, 0, L-1, y+5, 0, f"{POU}[axis=x]")
        else:
            p.murs(0, y+1, u, w-1, y+5, d-1, mats[haut])
            for q, L in H4: [q.box(a, y+1, 0, a, y+4, 0, PC) for a in (0, L-1)]; haut == "creme" and [pilastre(q, a, y+1, y+4) for a in (0, L-1)]; q.box(0, y+5, 0, L-1, y+5, 0, FT if haut == "creme" else FG if k == fl-1 else MO)
        if k == 1 and u: p.box(0, 5, -1, w-1, 5, -1, f"{POU}[axis=x]"); [n.libre(a, 4, -1, N_("console_pierre")) for a in range(0, w, 3)]
        elif k == 1: corniche(n, -1, w, 5) if haut != "bois" else [n.libre(a, 5, -1, N_("chevrons")) for a in range(w)] if 0 else None
    H4 = murs4(p, 0, u, w-1, d-1); p.box(1, h, u+1, w-2, h, d-2, "dark_oak_planks"); N2 = H4[0][0]
    # le toit
    if toit == "croupe": croupe(p, 0, u, w-1, d-1, h, 1, "lanterne" if r.random() < .6 else "balustre_or"); faite_ = h+min(w, d-u)//2
    else:
        i_, j_ = (1, 3) if toit == "x" else (0, 2); L = H4[i_][1]; o = 1 if pignon == "bois" else 0
        faite_ = deux_pans(p, 0-(o if toit == "x" else 0), u-(o if toit == "z" else 0), w-1+(o if toit == "x" else 0), d-1+(o if toit == "z" else 0), h, toit, 1); [chevrons(H4[c][0], H4[c][1], h-1) for c in ((0, 2) if toit == "x" else (1, 3))]
        for c in (i_, j_):
            q = H4[c][0]
            if pignon == "pierre": gradins_(q, L, h-1, c == i_ or r.random() < .5)
            else:
                for a in range(1, L-1): q.box(a, h+1, 0, a, h+min(a, L-1-a), 0, CR)
                for a in {(L-1)//2, L//2}: q.box(a, h, 0, a, h+min(a, L-1-a), 0, f"{POU}[axis=y]")
                q.box(0, h, 0, L-1, h, 0, f"{POU}[axis=x]"); L >= 9 and [q.set(a, h+2, 0, CRO) for a in (L//2-2, L//2+2)]; [p_.set((L-1)//2, faite_+(L % 2 == 0), -1, N_("balustre_or")) for p_ in (q,)]
            L >= 9 and pignon == "pierre" and not ("grande_baie" in O and c == 0) and [q.box(L//2-(L % 2 == 0), h+1, 0, L//2, h+2, 0, CRO)]
    # les ouvertures : la porte, la vitrine, les fenetres
    if g0:
        p.murs(0, 1, 0, w-1, 4, d-1, mats[bas]) if 0 else None; p.box(1, 1, 1, w-2, 4, 3, "air"); p.box(1, 1, 3, w-2, 4, 3, CR if bas == "crepi" else PC); p.box(1, 1, 3, w-2, 1, 3, RG); p.box(0, 0, 0, w-1, 0, 2, "o:pave_clair"); l_ = 3 if w < 12 else 4; arcade(n, w, 4 if fl > 1 else 3, l_, 1, 1, 1, 0, False); [n.box(0, y, 0, w-1, y, 0, FG) for y in (5,)]; n.box(-1, 5, -1, w, 5, -1, esc(TT, "south")) if fl == 1 else None; [W4[c][0].box(*((W4[c][1]-3, 1, 0, W4[c][1]-2, 3, 0) if c == 3 else (1, 1, 0, 2, 3, 0)), "air") for c in (1, 3)]; m_ = F(p, "north", 0, 3, w-1, d-1); porte_s(p, m_, da, "bois"); [m_.box(a, 2, 0, a+1, 3, 0, CRO) for a in (da-4, da+4) if 1 <= a and a+1 <= w-2]; [p.set(a, 4, 1, LPD) for a in (2, w-3)]
    else: porte_s(p, n, da, porte_)
    if "boutique" in O: a0, a1 = da+4, min(w-2, da+8); baie(n, a0, a1, 2, 4 if a1-a0 < 4 else 4, clef=False); [n.libre(a, 1, -1, N_(x)) for a, x in zip(range(a0, a1+1), {PAIN: ("presentoir_pain",)*5, BOU: ("presentoir_pomme", "presentoir_citron")*3, POT: ("amphore", "jarre", "trio_amphores", "vase_cerisier", "jarre"), HER: ("caisse_fleurie", "pot_fleuri")*3, PEC: ("etal_poissons",)*5}.get(theme, ("caisse_fleurie", "panier_osier")*3))]; store(n, a0-1, a1+1, 5 if u == 0 else 4) if u == 0 else None
    e_ = enseigne or ELY2[theme][2]
    if e_ and theme != LOG: n.set(da+3 if not g0 else 0, 4, -1 if not u else -2, N_("enseigne_"+e_))
    pris = [(0, 1, da-1, da+3)] if not g0 else []; "boutique" in O and pris.append((0, 1, da+3, da+9)); "tourelle" in O and pris.extend([(0, k, w-7, w) for k in range(1, 9)]+[(1, k, 0, 5) for k in range(1, 9)]); "balcon" in O and pris.append((0, 2, 0, w)); "oriel" in O and pris.append((0, fl if fl > 2 or "balcon" in O else 2, w//2-3, w//2+3)); "cheminee" in O and pris.extend((3, k, d//2-2, d//2+2) for k in range(1, 9)); "oriel_cote" in O and pris.append((1, 2, 1, 7)); "appentis" in O and pris.append((1, 1, 0, 99)); "grande_baie" in O and pris.extend((0, k, w//2-3, w//2+3) for k in range(2, 9)); porte_ == "porche" and pris.append((0, 1, da-3, da+4))
    for k in range(1, fl+1):
        for c, (q, L) in enumerate(W4 if k == 1 else H4):
            if g0 and k == 1 and c == 0: continue
            nb = max(1, (L-1)//4); l_ = 2 if (L // nb) % 2 == 0 or L > 9 else 1
            for i in range(nb):
                a = int(round((i+.5)*L/nb-l_/2)); a = max(1, min(L-1-l_, a))
                if any(c == x and k == y and a+l_ > s_ and a < e for x, y, s_, e in pris) or g0 and k == 1 and (c == 1 and a < 4 or c == 3 and a > L-6): continue
                y = 5*(k-1)+2; b_ = (haut if k > 1 else bas) == "bois"; s_ = (c+i+k) % 3
                if b_: q.box(a, y, 0, a+l_-1, y+1, 0, CRO); [q.box(x, y-1, 0, x, y+2, 0, f"{POU}[axis=y]") for x in (a-1, a+l_) if 0 < x < L-1]; q.libre(a, y-1, -1, N_("jardiniere_rose")) if s_ == 0 or c == 0 else None; l_ == 2 and (s_ == 0 or c == 0) and q.libre(a+1, y-1, -1, N_("jardiniere_rose"))
                else: fenetre(q, a, y, l_, 2, volets=s_ == 1 or c == 0 and k > 1, bac=c == 0 or s_ == 2)
    if "balcon" in O and not "tourelle" in O:
        for a in (2, w-3):
            if haut == "bois": N2.box(a, 7, 0, a, 8, 0, CRO); [N2.box(x, 6, 0, x, 9, 0, f"{POU}[axis=y]") for x in (a-1, a+1)]; N2.libre(a, 6, -1, N_("jardiniere_rose"))
            else: fenetre(N2, a, 7, 1, 2, volets=False, bac=True)
    if "grande_baie" in O: c_ = w//2; e = 1 if w % 2 else 0; N2.box(c_-2, h-3, 0, c_+1+e, h+2, 0, PC); baie(N2, c_-2+(1 if w % 2 else 0)-(1 if w % 2 else 0), c_+1+e-(0 if w % 2 else 0), h-3, h+2, clef=w % 2 == 1)
    if "balcon" in O: balcon(N2, w//2, 5, 5)
    if "oriel" in O: encorb(N2, w//2, 5*(fl if fl > 2 or "balcon" in O else 2)-5+1, 3, 3)
    if "oriel_cote" in O: encorb(H4[1][0], 4, 6, 3, 3)
    if "cheminee" in O: cheminee_mur(W4[3][0], d//2, faite_+2)
    elif toit != "croupe" and r.random() < .7: a, b = (w-3, d-3) if toit == "x" else (w-3, d-4); cheminee_(p, a, b, h, faite_+2)
    if "lucarne" in O and toit != "z": [lucarne(p, a, u+1, h+1) for a in ((w//2,) if w < 12 else (3, w-4))]
    cases = {(a, b) for a in range(1, w-1) for b in range(g0+1, d-1)}; ups = [(5*k, {(a, b) for a in range(1, w-1) for b in range(u+1, d-1)}) for k in range(1, fl)]
    if "tourelle" in O:
        ht = h+7; tourelle_(p, w-4, -2, ht, ("north", "east", "west", "south")); tr = {(a, b) for a in range(w-5, w+3) for b in range(-3, 5)}; cases -= tr; ups = [(y, c-tr) for y, c in ups]
        for k in range(fl): p.box(w-4, 5*k+1, 2, w-3, 5*k+3, 3, "air"); p.box(w-5, 5*k+1, 2, w-5, 5*k+3, 3, "air") if 0 else None; p.box(w-4, 5*k+1, 1, w-4, 5*k+2, 2, "air")
        for k in range(fl): p.set(w-1, 5*k+1, 0, N_(("table_basse_the", "fauteuil", "bureau")[k % 3])); p.set(w, 5*k+1, 0, N_(("coussin", "chevet", "chaise_turquoise")[k % 3])); p.set(w-2, 5*k+4, 1, LPD); p.set(w, 5*k+1, 2, N_("amphore"))
    if "appentis" in O: appentis_(p, w, 1, d-2)
    if "treille" in O and not g0 and porte_ != "porche":
        a0, a1 = da-2, da+3; [p.box(a, 1, -3, a, 3, -3, COL) for a in (a0, a1)]; [p.set(a, 1, -3, MO) for a in (a0, a1)]; [p.box(a, 4, -3, a, 4, -1, f"{POU}[axis=z]") for a in range(a0, a1+1, 1) if (a-a0) % 5 == 0]; p.box(a0-1, 5, -3, a1+1, 5, -3, f"{POU}[axis=x]"); [p.libre(a, 5, b, "spruce_slab[type=bottom]") for a in range(a0, a1+1, 2) for b in (-2, -1)]; [p.libre(a, 5 if (a-a0) % 2 else 6, b, "o:haie_ely") for a in range(a0, a1+1) for b in (-3, -2, -1) if r.random() < .55]; [p.libre(a, 4, -3, N_("glycine_cascade")) for a in range(a0+1, a1)]
    if "banniere" in O: [banniere(N2, a, h-1) for a in (1, w-2)] if fl > 1 else None
    (r.random() < .8 or "verdure" in O) and verdure(N2, 0, w-1, h-1, .45, 4, .45, b=-1); verdure(H4[1][0], 0, d-1, h-1, .4, 4, .4); verdure(H4[3][0], 0, d-1, h-2, .4, 4, .5); fl > 1 and verdure(W4[2][0], 0, w-1, 5, .4, 4, .3)
    MAISONS.append((theme, *p.at(da, -2-g0), p.y+1, *p.at(w//2, d//2)))
    meub(p, cases, ups, theme, (0, min(0, u), w-1, d-1)); [LOGIS.append((f"maison {p.x} {p.z} etage {k}", *p.at(w//2, d//2)[:1], p.y+1+5*k, p.at(w//2, d//2)[1], 3)) for k in range(fl)]; return faite_
# w, d, etages, bas, haut, toit, pignon, porte, options
LOGIS, MAISONS = [], []   # MAISONS : le metier, le pas de la porte (x, z, y), le milieu (x, z) ; pour les habitants (postes.py)
MODELES_ = {
 "pignon": (9, 11, 2, "creme", "creme", "z", "pierre", "arc", ("grande_baie", "cheminee")), "oriel": (11, 9, 2, "creme", "bois", "x", "pierre", "arc", ("oriel", "lucarne")), "haute": (9, 10, 3, "granit", "bois", "z", "bois", "bois", ("avance", "balcon")),
 "croupe": (11, 10, 2, "crepi", "creme", "croupe", None, "arc", ("balcon", "cheminee")), "basse": (12, 9, 1, "creme", None, "x", "pierre", "porche", ("lucarne", "appentis")), "tour": (13, 10, 2, "creme", "creme", "x", "pierre", "arc", ("tourelle", "treille")),
 "arcades": (13, 11, 2, "creme", "crepi", "x", "pierre", "bois", ("arcade", "lucarne")), "etroite": (8, 10, 3, "creme", "crepi", "croupe", None, "arc", ("oriel", "cheminee")), "bois": (10, 9, 2, "granit", "bois", "x", "bois", "bois", ("avance", "lucarne")),
 "petite": (9, 8, 1, "crepi", None, "z", "bois", "bois", ("cheminee",)), "treille": (10, 9, 2, "crepi", "crepi", "x", "pierre", "arc", ("treille", "oriel_cote")), "villa": (14, 11, 2, "creme", "creme", "croupe", None, "porche", ("balcon", "banniere", "lucarne")),
 "boutique": (12, 9, 2, "creme", "bois", "x", "pierre", "arc", ("boutique", "lucarne")), "boutique_z": (11, 11, 2, "granit", "creme", "z", "pierre", "arc", ("boutique", "grande_baie")), "boutique_t": (12, 10, 2, "crepi", "crepi", "croupe", None, "arc", ("boutique", "balcon")), "halle": (14, 10, 1, "creme", None, "croupe", None, "bois", ("arcade", "lucarne")),
 "japon": (11, 9, 1, "bois", None, "croupe", None, "bois", ("verdure",)), "japon_h": (12, 10, 2, "bois", "bois", "croupe", None, "bois", ("avance", "balcon")), "japon_z": (10, 10, 2, "bois", "crepi", "z", "bois", "bois", ("oriel",)),
 "pecheur": (9, 8, 1, "granit", None, "x", "bois", "bois", ("appentis",)), "pecheur_h": (9, 9, 2, "granit", "bois", "z", "bois", "bois", ("avance",)), "mas": (13, 10, 2, "granit", "granit", "x", "pierre", "arc", ("treille", "cheminee")), "mas_b": (12, 9, 1, "granit", None, "x", "pierre", "porche", ("cheminee", "appentis")),
 "boutique_h": (11, 9, 3, "creme", "bois", "z", "bois", "arc", ("boutique", "oriel"))}
def pose_maison(p, nom, theme=LOG, av=1, plus=(), **k):
    w, d, fl, bas, haut, toit, pig, por, opt = MODELES_[nom]; return maison(p, w, d, fl, bas, haut, toit, pig, theme, None, tuple(opt)+tuple(plus), por, av, **k)
