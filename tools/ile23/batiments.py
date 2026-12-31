"""Les batiments de l'ile d'automne. Chacun est pose par un crayon : la facade regarde le nord avant rotation, son milieu est a = 0, elle est en b = 0."""
from interieurs import *
LOGIS = []   # (nom, x, y, z, rayon) : les pieces a atteindre a pied
def piece(nom, p, a, y, b, r=2): x, z = p.at(a, b); LOGIS.append((nom, x, p.y+y, z, r))
def sol_autour(p, a0, b0, a1, b1): solide(p, a0, b0, a1, b1)
def auberge(p, nom="auberge"):
    """L'auberge : pignon au-dessus de la porte, galerie a l'etage, auvents rayes et tables dehors, pavillon noir."""
    sol_autour(p, -13, -8, 13, 12); M = Maison(p, -9, 0, 9, 10, 1, (5, 5)); M.toit("x"); f = M.aile("n", -7, 3); cheminee(p, 6, 7, 1, M.faite+4, 2); mat(p, -2, f+1, 0, 6)
    M.porte("n", -2, double=False); degres(p, -3, -1, 1, -1); [p.set(a, 1, -1, PF) for a in (-4, 0)]; [p.set(a, 2, -1, ob("tonneau_automne")) for a in (-4, 0)]
    M.fen("n", -7, 0, 2, 2, fleurs=False); M.fen("n", 2, 0, 2, 2, fleurs=False); M.fen("n", 6, 0, 2, 2, fleurs=False); M.fen("n", -3, 1, 3, 2); M.balcon("n", 3, 10, 1, 3, porte=5); M.fen("n", 7, 1, 2, 2, fleurs=False); M.ban("n", 1, 6, "ban_rayee"); M.ban("n", -6, 6, "ban_rayee")
    M.auvent("n", -10, -5, 5, 3); auvent(p, 3, 10, 4, -4, 2, -1, True, 0); [tablee(p, a, b, 2) for a, b in ((-9, -4), (4, -5), (8, -6))]; cageots(p, -12, -1, 1, 2); lampadaire(p, -12, -7); lampadaire(p, 12, -7)
    for c in "ew": M.fen(c, 2, 0); M.fen(c, 7, 0); M.fen(c, 2, 1); M.fen(c, 7, 1)
    M.fen("s", -6, 0); M.fen("s", -6, 1); M.fen("s", 0, 1); M.escalier(-8, 9, "e", 0) if 0 else M.escalier(2, 9, "e", 0)
    g = [(a, b) for a in range(1, 9) for b in (8, 9)]; q = Piece(p, -8, 1, 8, 9, 1, 5, [("n", -2)], g); i_taverne(q, "w", "e"); orne(q); y = 6; p.box(-2, y+1, 1, -2, y+4, 9, TC); p.box(-2, y+4, 1, -2, y+4, 9, po("z")); p.box(-8, y+1, 5, -3, y+4, 5, TC); p.box(-2, y+1, 7, -2, y+2, 7, "air"); p.box(-1, y+1, 3, -1, y+1, 3, "air")
    for b in (3, 7): p.set(-2, y+1, b, "dark_oak_door[facing=west,half=lower,hinge=left]"); p.set(-2, y+2, b, "dark_oak_door[facing=west,half=upper,hinge=left]")
    i_chambre(Piece(p, -8, 1, -3, 4, 6, 5, [("e", 3)]), "w"); i_chambre(Piece(p, -8, 6, -3, 9, 6, 5, [("e", 7)]), "w"); q = Piece(p, -1, 1, 8, 9, 6, 5, [("n", 5), ("w", 3), ("w", 7)], [(a, b) for a in range(1, 9) for b in (8, 9)]); q.suite("n", ["etagere_livres_fort", "fauteuil", "table_fort", "fauteuil"]); q.suite("e", ["commode", None, "armoire", None, "coffre_tresor" if 0 else "caisse_fort"]); q.tapis(1, 3, 6, 6); q.poutres()
    [p.set(a, y+1, 8, BAR) for a in range(3, 7)]; piece(nom, p, 0, 2, 4); piece(nom+" etage", p, 3, 7, 5); piece(nom+" chambre", p, -5, 7, 3, 2)
def logis(p, nom, w=4, d=8, hs=(5,), ax="z", y=0, auv=None, balc=False, chem="e", metier=None, porte=0, ban=None, ens=None, lucarne=False, sol=2, pierre=0, foyer=True, mur=TC, fl=True):
    """Une maison de village. ax z : le pignon sur la rue. metier : ce qu'on trouve au rez-de-chaussee."""
    sol and sol_autour(p, -w-sol, -3 if sol > 1 else -2, w+sol, d+sol); M = Maison(p, -w, 0, w, d, y, hs, mur=mur, pierre=pierre); top = M.toit(ax); et = len(hs) > 1; h0 = hs[0]; yt = M.yt
    M.porte("n", porte); y and degres(p, porte-1, porte+1, y, -1)
    autres = [u for u in ([-w+2, w-3] if w > 4 else [-w+1, w-2]) if abs(u+.5-porte) > 2 or u+1 < porte-1 or u > porte+1]; [M.fen("n", u, 0, 2, 2, fleurs=fl and auv is None) for u in autres]
    g = [(a, b) for a in range(-w+1, -w+1+h0) for b in ((d-1,) if d < 9 else (d-1, d-2))]+[(a, d-2 if d < 9 else d-3) for a in (-w+1, -w+2)] if et else []
    if et: [M.fen("n", u, 1) for u in ((-w+2, w-3) if w > 3 else (-1,)) if not (balc and abs(u+.5) < 2)]; M.escalier(-w+1, d-1, "e", 0)
    if ax == "z" and w >= 4: M.fen("n", -1, len(hs)-1, 3 if w > 4 else 1, 2, dy=hs[-1]-(1 if 0 else 0)+0); [p.set(a, yt+1, d, FEN+"[facing=south]") for a in (-1, 0, 1)]
    if ax == "x" and lucarne: M.aile("n", max(-w, porte-3), min(w, porte+3))
    for c in "ew":
        for b in ((2, d-3) if d > 8 else (d//2-1,)):
            for e in range(len(hs)):
                if not (c == chem and abs(b-(d//2-1)) < 3 and foyer): M.fen(c, b, e, fleurs=e > 0 or fl)
    M.fen("s", 0 if et else -1, 0); et and M.fen("s", -1, 1)
    if chem: a = w-1 if chem == "e" else -w; cheminee(p, a, d//2-1, y+1 if 0 else y+h0, top+2, 2)
    if auv: M.auvent("n", *auv, y+4, 2)
    if balc: M.balcon("n", -w, w, 1, 2, porte=0 if w > 3 else 0)
    if ban: M.ban("n", porte+(2 if porte < w-2 else -2), y+h0+1 if et else yt, ban if isinstance(ban, str) else "ban_petite", 1, 3 if ban == "ban_rayee" else 2)
    if ens: p.set(w-1 if porte < 1 else -w+1, y+4, -1, ob("enseigne2_"+ens, "north")); p.set(w-1 if porte < 1 else -w+1, y+5, -1, po("z"))
    q = Piece(p, -w+1, 1, w-1, d-1, y, h0, [("n", porte)], g, None); mt = metier or "logis"
    if mt == "logis": i_logis(q, "s" if not et else "w" if chem == "e" else "e", chem if foyer else None)
    elif mt == "taverne": i_taverne(q, "w", "e")
    else: {"boulanger": i_boulanger, "herbo": i_herbo, "carto": i_carto, "entrepot": i_entrepot, "boutique": i_boutique, "forge": i_forge, "caserne": i_caserne, "cuisine": i_cuisine, "chambre": i_chambre}[mt](q, *(["e"] if et and mt in ("boutique", "herbo", "carto", "cuisine") else []))
    orne(q); piece(nom, p, porte, y+1, 2)
    if et:
        q = Piece(p, -w+1, 1, w-1, d-1, y+h0, hs[1], [("n", 0)] if balc else [], g+[(-w+1+h0, d-1), (-w+1+h0, d-2)]); [p.set(a, y+h0+1, g[0][1]-1 if d < 9 else d-3, BAR) for a in range(-w+2, -w+h0)]; i_chambre(q, "e" if chem != "e" else "w" if d > 8 else "e", w > 3); orne(q); piece(nom+" etage", p, 0, y+h0+1, 3)
    return M
def lucarne_fen(p, a, y, b): p.set(a, y, b, FEN+"[facing=north]")
def boulangerie(p, nom="boulangerie"):
    """Le four de pierre a gauche sous sa grande cheminee, le corps a pignon, l'etal de pains sous l'auvent raye."""
    sol_autour(p, -11, -5, 11, 11); M = Maison(p, -4, 0, 4, 9, 0, (5, 5)); M.toit("z"); A = Maison(p, 4, 1, 10, 7, 0, (4,)); A.toit("x", sans="0"); B = Maison(p, -9, 2, -4, 8, 0, (4,)); B.toit("x", sans="1"); p.box(-4, 1, 0, 4, 5, 0, TC); M_ = M
    for a in (-4, 0, 4): p.box(a, 1, 0, a, 9, 0, po())
    p.murs(-4, 1, 0, 4, 1, 9, PF); M.porte("n", 1); M.fen("n", -1, 1, 3, 2); M.fen("n", 0, 1, 1, 2, dy=5, fleurs=False, volets=False); M.ban("n", 3, 4, "ban_roue", 2, 4) if 0 else M.ban("n", -3, 3, "ban_roue", 2, 4)
    # le grand four, dehors, avec son bois
    p.box(5, 1, -1, 9, 3, 1, PF); p.box(6, 1, -1, 8, 1, -1, "air"); [p.set(a, 1, -1, ob("tas_bois")) for a in (6, 7, 8)]; p.box(6, 3, -1, 8, 3, -1, "air"); [p.set(a, 3, 0, "campfire[facing=north,lit=true]") for a in (6, 7, 8)]; [p.set(a, 3, -1, ob("plateau_pain")) for a in (6, 7, 8)]; p.box(5, 4, -1, 9, 4, 1, PF); p.box(6, 4, -1, 8, 4, -1, esc(PF, "south")) if 0 else None; p.box(5, 5, 0, 9, 5, 2, PF); cheminee(p, 6, 0, 5, 14, 2); p.set(4, 1, -1, ob("panier_ble")); [p.set(10, j, 0, ob("tonneau_fort")) for j in (1,)]; [p.set(a, 2, b, ob("caisse_fort")) for a, b in ()]
    M_.auvent("n", -9, -4, 4, 3); [p.set(a, 1, 1, ob("comptoir_vitrine")) for a in range(-9, -4)]; [p.set(a, 1, -1, ob("cageot_pains")) for a in (-7, -6)]; p.box(-9, 1, 2, -4, 3, 2, TC); B.fen("n", -8, 0, 3, 2, volets=False, fleurs=False); cageots(p, -11, 0, 1, 2, (0, 1)); p.set(-9, 3, -1, LAM+"[facing=north]"); M.lampe("n", 3, 3)
    p.box(-4, 1, 4, -4, 2, 4, "air"); p.box(4, 1, 5, 4, 2, 5, "air"); q = Piece(p, -3, 1, 3, 8, 0, 5, [("n", 1), ("w", 4), ("e", 5)], [(a, 8) for a in range(-3, 3)]+[(a, 7) for a in range(-3, 3)]); M.escalier(-3, 8, "e", 0); i_boulanger(q, "s") if 0 else None; q.suite("n", ["vitrine_gateaux", "comptoir_vitrine"]); q.suite("e", ["etagere_pain", "etagere_pain", None, "panier_ble"]); q.suite("w", ["etagere_pain", "etagere_pain", None, "sacs_farine"]); q.poutres(); piece(nom, p, 1, 1, 2)
    q = Piece(p, 5, 2, 9, 6, 0, 4, [("w", 5)]); q.p.set(7, 1, 2, ob("four_pain", "south")); q.pris |= {(6, 2), (7, 2), (8, 2)}; q.suite("s", ["etagere_pain", "sacs_farine", "etagere_pain", "panier_ble", "sacs_farine"]); p.set(7, 1, 4, ob("table_boulanger")); p.set(7, 3, 5, LAP); q = Piece(p, -8, 3, -5, 7, 0, 4, [("e", 4)]); q.suite("s", ["etagere_pain"]*4); q.suite("w", ["sacs_farine", "tonneau_fort", "panier_ble"]); piece(nom+" fournil", p, 8, 1, 5)
    A.fen("e", 3, 0); q = Piece(p, -3, 1, 3, 8, 5, 5, [], [(a, b) for a in range(-3, 4) for b in (7, 8)]); i_chambre(q, "w"); M.fen("e", 3, 1); M.fen("s", -1, 1); [p.set(a, 6, 6, BAR) for a in (-1, 0)] if 0 else None; piece(nom+" etage", p, 2, 6, 7)
def forge(p, nom="forge"):
    """La forge ouverte : la ferme de bois du pignon, le foyer au fond, l'enclume sur sa dalle, la meule et le charbon sous l'appentis, la grue."""
    sol_autour(p, -14, -6, 12, 12); M = Maison(p, -6, 0, 6, 10, 0, (6,), sol="o:pave_automne"); top = M.toit("z", mur=PS); M.ouvre("n", -5, 5, 1, 5); p.box(-5, 6, 0, 5, 6, 0, po("x")); [p.box(a, 1, 0, a, 5, 0, po("y", "miel")) for a in (-6, 6)]; [p.set(a, 5, 0, esc(PS, f, True)) for a, f in ((-5, "west"), (5, "east"))]; [p.set(a, 4, 0, "o:croix_bois[facing=north]") for a in (-5, 5)]
    for k in range(1, 5): p.set(-k, 11-k, 0, po("x")); p.set(k, 11-k, 0, po("x"))
    p.box(0, 7, 0, 0, 12, 0, po()); [p.set(a, 1, -1, PF) for a in (-7, -6, 6, 7)]; [p.set(a, 2, -1, PF) for a in (-6, 6)]
    q = Piece(p, -5, 1, 5, 9, 0, 6, [("n", 0), ("n", -2), ("n", 2), ("e", 5)]); i_forge(q, "s"); cheminee(p, -1, 9, 7, top+3, 2); p.set(-3, 5, -1, LAM+"[facing=north]"); p.set(0, 5, 2, LAP); q.ban("w", 4, "ban_marteau", 2, 3, 2); mat(p, 0, top+1, 0, 5); p.set(0, 0, 3, DF); p.set(0, 1, 3, "anvil[facing=east]") if p.get(0, 1, 3) <= 1 else None
    # l'appentis de droite, et la petite aile de gauche
    appentis(p, 0, 9, -7, 6, 5, "w")
    [p.box(-12, 1, b, -12, 2, b, po()) for b in (0, 5, 9)]; p.box(-12, 3, 0, -12, 3, 9, dal(PS)) if 0 else None; p.set(-9, 1, 1, ob("meule_grande")); [p.set(a, 1, b, ob("bac_charbon")) for a in (-11, -10) for b in (4, 5)]; p.set(-8, 1, 8, ob("tas_bois")); p.set(-9, 1, 8, ob("tas_bois")); p.set(-8, 3, 3, LAP); p.set(-11, 1, 8, ob("lingots")); USED[p.rect(-13, -1, -7, 10)] = True
    A = Maison(p, 6, 2, 11, 9, 0, (4,)); A.toit("z", sans=""); A.fen("n", 8, 0, 2, 2); A.fen("e", 5, 0); p.box(6, 1, 5, 6, 2, 5, "air"); q = Piece(p, 7, 3, 10, 8, 0, 4, [("w", 5)]); q.suite("e", ["armure", "ratelier_lances", "etagere_haute", "caisse_fort"]); q.suite("s", ["tonneau_fort", "lingots", "etabli_fort"]); p.set(9, 3, 5, LAP); cageots(p, 9, 0, 1, 2); A.ban("n", 7, 1, "ban_petite", 1, 2)
    grue(p, -9, 11, 0, 5, "w", h=14); piece(nom, p, 0, 1, 4); piece(nom+" reserve", p, 8, 1, 5)
def grue(p, a, b, y, L=6, d="w", charge="caisse_suspendue", h=6):
    """Une grue de bois : le mat, la fleche en pente, l'etai, la chaine et sa caisse."""
    dx, dz, f = COTE[d]; ax = "x" if dx else "z"; p.box(a, y, b, a, y+h, b, po()); p.set(a, y+h+1, b, dal(PS))
    for k in range(-1, L+1): p.set(a+dx*k, y+h-1+(k+1)//3, b+dz*k, po(ax))
    for k in range(1, 4): p.set(a+dx*k, y+h-5+k, b+dz*k, po("y"))
    yy = y+h-1+(L+1)//3; [p.set(a+dx*L, yy-k, b+dz*L, "o:grosse_chaine[facing=north]") for k in (1, 2)]; p.set(a+dx*L, yy-3, b+dz*L, ob(charge))
def herboriste(p, nom="herboriste"):
    """La maison haute, son etal d'herbes qui sechent et la serre de verre a gauche."""
    sol_autour(p, -10, -6, 12, 11); M = Maison(p, -7, 0, 1, 9, 0, (5, 5)); M.toit("z"); cheminee(p, 0, 5, 5, M.faite+2, 2); M.porte("n", -1); M.fen("n", -4, 1, 3, 2); M.ban("n", -1, 6, "ban_rayee") if 0 else M.ban("n", 0, 3, "ban_petite", 1, 2)
    [p.set(a, 5-(k+1)//2, -k, dal(TO, k % 2 == 1)) for a in range(-8, 2) for k in (1, 2)]; [p.box(a, 1, -2, a, 3, -2, po()) for a in (-8, -3)]; [p.set(a, 3, -1, ob("bouquet_seche")) for a in (-7, -6, -5, -4)]; [p.set(a, 1, -1, ob(n)) for a, n in ((-7, "etagere_potions"), (-6, "etagere_pots"), (-5, "etagere_potions"), (-4, "etagere_pots"))]; [p.set(a, 2, -1, ob(n)) for a, n in ((-7, "etagere_pots"), (-5, "etagere_potions"), (-4, "etagere_potions"))]; p.set(-8, 3, -3, LAM+"[facing=north]")
    # la serre
    p.box(3, 0, -1, 10, 0, 8, "o:pave_automne"); p.murs(3, 1, -1, 10, 1, 8, PF); [p.murs(3, y, -1, 10, y, 8, "o:verre_serre[facing=north]") for y in (2, 3)]; [p.box(a, 2, b, a, 3, b, "o:verre_serre[facing=east]") for a in (3, 10) for b in range(0, 8)]
    for a in (3, 6, 10): [p.box(a, 1, b, a, 4, b, po("y", "miel")) for b in (-1, 8)]
    for b in (-1, 3, 8): [p.box(a, 1, b, a, 4, b, po("y", "miel")) for a in (3, 10)]
    p.murs(3, 4, -1, 10, 4, 8, po("z", "miel")); [p.box(3, 4, b, 10, 4, b, po("x", "miel")) for b in (-1, 8)]
    for i in range(4):
        for b in range(-1, 9): m = b in (-1, 3, 8); [p.set(a, 5+i, b, "o:poutre_miel[axis=y]" if m else f"o:verre_serre[facing={f}]" if 0 else "glass") for a, f in ((3+i, "east"), (10-i, "west"))]
    for b in (-1, 8): [p.box(4+i, 5+i, b, 9-i, 5+i, b, "o:verre_serre[facing=north]") for i in range(3)]
    p.box(6, 9, -1, 7, 9, 8, dal("o:planches_miel")); p.set(5, 1, -1, "dark_oak_door[facing=south,half=lower,hinge=left]"); p.set(5, 2, -1, "dark_oak_door[facing=south,half=upper,hinge=left]")
    for b in range(1, 8):
        for a in (4, 8, 9): p.set(a, 1, b, "o:herbe_feuilles"); p.set(a, 2, b, tire(["o:fleurs_braise", "o:lavande", "o:fleurs_corail", "o:tomates", "o:lavande", "sunflower[half=lower]" if 0 else "o:touffe_olive"]))
    p.set(6, 4, 4, LAP); [lierre(p, a, 5, -2, "north", int(RK.integers(2, 5)), ha(.3)) for a in (3, 4, 9, 10, 2)]
    q = Piece(p, -6, 1, 0, 8, 0, 5, [("n", -1)], [(a, b) for a in range(-6, 0) for b in (7, 8)]+[(-6, 6), (-5, 6), (-4, 6)]); M.escalier(-6, 8, "e", 0); i_herbo(q, "e"); piece(nom, p, -1, 1, 3); piece(nom+" serre", p, 6, 1, 4); q = Piece(p, -6, 1, 0, 8, 5, 5, [], [(a, b) for a in range(-6, 1) for b in (7, 8)]); i_chambre(q, "n", False); M.fen("w", 3, 1); M.fen("w", 3, 0); M.fen("s", -4, 1); piece(nom+" etage", p, -1, 6, 6)
    massif(p, 3, -5, 9, -3); massif(p, -9, -6, -6, -4); [p.set(a, 2, b, "o:lavande") for a, b in ((4, -4), (6, -4), (8, -4), (-8, -5))]
def taverne(p, nom="taverne"):
    """La grande taverne : trois tonneaux geants sous la galerie, le beffroi, la banniere, les parasols de la cour."""
    sol_autour(p, -14, -13, 16, 11); M = Maison(p, -13, 0, 5, 10, 0, (5, 5)); M.toit("x"); M.aile("n", -7, 3); M.porte("n", -2, double=True); M.ban("n", -3, 7, "ban_roue", 2, 4) if 0 else drap(p, -3, 6, -1, "north", "ban_roue", 2, 4); [M.fen("n", u, 1) for u in (-11, -7, 2)]; [M.fen("n", u, 0, 2, 2, fleurs=False) for u in (-11, -7, 2)]; M.balcon("n", -13, -6, 1, 2, False); M.balcon("n", 2, 5, 1, 2, False)
    # la halle aux tonneaux et la tour
    p.box(6, 0, 0, 15, 0, 10, "o:pave_automne"); p.box(6, 1, 7, 15, 4, 7, PS); USED[p.rect(5, -3, 16, 11)] = True
    for a in (6, 10, 15): p.box(a, 1, 0, a, 4, 0, po()); p.set(a, 1, 0, PF)
    p.box(15, 1, 1, 15, 4, 6, PS); p.box(6, 5, 0, 15, 5, 7, PM); p.box(6, 5, 0, 15, 5, 0, po("x")); [p.set(a, 2, 4, ob("tonneau_geant")) for a in (8, 13)]; [p.box(a-1, 1, 5, a+1, 3, 6, "barrier") for a in (8, 13)]; [p.set(a, y, 4, "barrier") for a0 in (8, 13) for a in (a0-1, a0, a0+1) for y in (1, 2, 3) if (a, y) != (a0, 2)]; p.set(10, 3, 2, LAP); p.set(6, 3, -1, LAM+"[facing=north]"); p.set(15, 3, -1, LAM+"[facing=north]")
    [p.set(a, 6, b, BAR) for a in range(6, 16) for b in (0, 7) if b or a < 12]; [p.set(15, 6, b, BAR) for b in range(1, 7)]
    tour_bois(p, 11, 3, 6, 5); p.box(5, 6, 3, 5, 7, 3, "air"); p.set(5, 6, 3, "dark_oak_door[facing=east,half=lower,hinge=left]"); p.set(5, 7, 3, "dark_oak_door[facing=east,half=upper,hinge=left]")
    q = Piece(p, -12, 1, 4, 9, 0, 5, [("n", -2)], [(a, b) for a in range(-3, 4) for b in (8, 9)]+[(a, b) for a in (-5, -4, -3, -2) for b in (6, 7, 8, 9)]); M.escalier(-2, 9, "e", 0); i_taverne(q, "w", "e"); orne(q); q = Piece(p, -12, 1, 4, 9, 5, 5, [("e", 3)], [(a, b) for a in range(-2, 5) for b in (8, 9)]); i_taverne(q, "w", "e"); [p.set(a, 6, 8, BAR) for a in range(-1, 3)]; cheminee(p, 3, 5, 10, M.faite+2, 2)
    [parasol(p, a, b) for a, b in ((-8, -9), (1, -8), (10, -9))]; [tablee(p, a, b, 2) for a, b in ((-4, -5), (6, -5), (12, -4))]; borne_l(p, -13, -12); borne_l(p, 15, -12); [M.fen("s", u, 0) for u in (-11, -7)]; [M.fen("s", u, 1) for u in (-11, -7, -3)]; piece(nom, p, -4, 1, 4); piece(nom+" etage", p, -4, 6, 4); piece(nom+" terrasse", p, 13, 6, 3)
def tour_bois(p, a, b, y, h=5, r=2, drapeau=True, acces=True):
    """Le sommet d'une tour : une galerie de bois sur consoles, quatre poteaux, des lanternes, un toit d'or, le pavillon."""
    p.box(a-r, y, b-r, a+r, y+h-1, b+r, "air"); p.murs(a-r, y, b-r, a+r, y+h-1, b+r, TC); p.coins(a-r, y, b-r, a+r, y+h-1, b+r, po()); y2 = y+h; R = r+1
    p.box(a-R, y2, b-R, a+R, y2, b+R, PM); p.murs(a-R, y2, b-R, a+R, y2, b+R, po("x")); [p.box(a+s, y2, b-r, a+s, y2, b+r, po("z")) for s in (-R, R)]; p.murs(a-R, y2+1, b-R, a+R, y2+1, b+R, BAR); p.coins(a-R, y2+1, b-R, a+R, y2+1, b+R, po()); [p.set(a+i, y2+2, b+k, LAN) for i in (-R, R) for k in (-R, R)]
    p.coins(a-r, y2+1, b-r, a+r, y2+3, b+r, po()); p.murs(a-r, y2+4, b-r, a+r, y2+4, b+r, po("x")); [p.box(a+s, y2+4, b-r+1, a+s, y2+4, b+r-1, po("z")) for s in (-r, r)]; t = croupe(p, a-r, b-r, a+r, b+r, y2+5, ov=2); [p.set(a+i, y2+3, b+k, LAP) for i, k in ((-r-1, -r-1), (r+1, -r-1), (-r-1, r+1), (r+1, r+1))] if 0 else None; p.set(a, y2+3, b, LAP); p.set(a, y2+4, b, PS); drapeau and mat(p, a, t, b, 5, False)
    for c, (dx, dz, f) in COTE.items(): p.set(a+dx*r, y+h-3, b+dz*r, FEN+f"[facing={f}]")
    if acces: p.box(a+1, y, b+r-1, a+1, y2, b+r-1, "ladder[facing=north]"); p.set(a+1, y2+1, b+r-1, "air"); p.box(a, y, b-r, a, y+1, b-r, "air")
    return t
def tour_pierre(p, a, b, y0, y1, r=3, porte="n", nom=None, drapeau=True, rond=True, baies=True, coiffe="bois"):
    """Une tour de pierre, ses poteaux sombres, son escalier en vis, et sa galerie sous un toit d'or."""
    p.box(a-r, y0, b-r, a+r, y1, b+r, PF); i = r-1; p.box(a-i, y0+1, b-i, a+i, y1, b+i, "air"); p.box(a-i, y0, b-i, a+i, y0, b+i, DF)
    if rond: [p.box(a+x, y0+1, b+z, a+x, y1, b+z, po()) if 0 else p.box(a+x, y0+1, b+z, a+x, y1, b+z, "air") for x in (-r, r) for z in (-r, r)]; [p.box(a+x, y0+1, b+z, a+x, y1, b+z, PF) for x in (-i, i) for z in (-i, i)]
    for x, z in ((0, -r), (0, r), (-r, 0), (r, 0)): p.box(a+x, y0+3, b+z, a+x, y1, b+z, po()) if 0 else None
    y2 = y1+1; R = r+1; p.box(a-R, y2, b-R, a+R, y2, b+R, PM); p.murs(a-R, y2, b-R, a+R, y2, b+R, po("x")); [p.box(a+s, y2, b-r, a+s, y2, b+r, po("z")) for s in (-R, R)]; p.murs(a-R, y2+1, b-R, a+R, y2+1, b+R, BAR); [p.box(a+x, y2+1, b+z, a+x, y2+1, b+z, po()) for x in (-R, R) for z in (-R, R)]; [p.set(a+x, y2+2, b+z, LAN) for x in (-R, R) for z in (-R, R)]
    for x in (-r, r): [p.set(a+x, y2-1, b+z, esc(PS, "east" if x > 0 else "west", True)) for z in range(-i, i+1)]; [p.set(a+z, y2-1, b+x, esc(PS, "south" if x > 0 else "north", True)) for z in range(-i, i+1)]
    # la vis : elle tourne le long du mur et debouche sur la galerie
    ring = [(x, -i) for x in range(-i, i)]+[(i, z) for z in range(-i, i)]+[(x, i) for x in range(i, -i, -1)]+[(-i, z) for z in range(i, -i, -1)]; F_ = ["east"]*(2*i)+["south"]*(2*i)+["west"]*(2*i)+["north"]*(2*i); ring = [q for q in ring if not (rond and abs(q[0]) == i and abs(q[1]) == i)] if 0 else ring; n = y2-y0; dp_ = {"n": i, "e": 3*i, "s": 5*i, "w": 7*i}[porte]; k0 = next((k for k in [(dp_+1+j) % (8*i) for j in range(8*i-4)] if all((k+n-j) % (2*i) for j in (1, 2, 3))), dp_+1)
    if rond:
        for x in (-i, i):
            for z in (-i, i): p.box(a+x, y0+1, b+z, a+x, y1, b+z, "air")
    for k in range(n): x, z = ring[(k0+k) % len(ring)]; p.set(a+x, y0+1+k, b+z, esc(DF, F_[(k0+k) % len(ring)])); k and p.set(a+x, y0+k, b+z, esc(DF, OPP[F_[(k0+k) % len(ring)]], True)); 
    for k in range(max(0, n-4), n): x, z = ring[(k0+k) % len(ring)]; p.set(a+x, y2, b+z, "air") if k < n-1 else p.set(a+x, y2, b+z, esc(DF, F_[(k0+k) % len(ring)]))
    p.box(a, y0+4, b, a, y1-1, b, "air"); [p.set(a, y, b, "chain[axis=y]") for y in range(max(y0+4, y1-6), y1+1)]; p.set(a, max(y0+3, y1-7), b, LAP)
    for c, (dx, dz, f) in COTE.items():
        for y in range(y0+5, y1-2, 6): p.set(a+dx*r, y, b+dz*r, FEN+f"[facing={f}]"); p.set(a+dx*r, y+1, b+dz*r, FEN+f"[facing={f}]")
    dx, dz, f = COTE[porte]; g = OPP[f]; p.set(a+dx*r, y0+1, b+dz*r, f"dark_oak_door[facing={g},half=lower,hinge=left]"); p.set(a+dx*r, y0+2, b+dz*r, f"dark_oak_door[facing={g},half=upper,hinge=left]"); p.set(a+dx*r, y0+3, b+dz*r, po("x" if dz else "z")); [p.set(a+dx*(r+1)+(s if dz else 0), y0+3, b+dz*(r+1)+(s if dx else 0), LAM+f"[facing={f}]") for s in (-1, 1)]
    # la galerie
    h = 4; p.coins(a-i, y2+1, b-i, a+i, y2+h-1, b+i, po()); p.murs(a-i, y2+h, b-i, a+i, y2+h, b+i, po("x")); [p.box(a+s, y2+h, b-i+1, a+s, y2+h, b+i-1, po("z")) for s in (-i, i)]
    if coiffe == "bois": t = croupe(p, a-i, b-i, a+i, b+i, y2+h+1, ov=2); p.set(a, y2+h, b, PS); p.set(a, y2+h-1, b, LAP); [p.set(a+x, y2+h, b+z, LAP) for x in (-i-1, i+1) for z in (-i-1, i+1)]; drapeau and mat(p, a, t, b, 5, r > 2)
    USED[p.rect(a-R, b-R, a+R, b+R)] = True; nom and (piece(nom, p, a, y0+1, b, 1), piece(nom+" haut", p, a, y2+1, b, 3)); return y2
def mairie(p, nom="mairie"):
    """L'hotel de ville : arcades de pierre, etage a colombages, beffroi a horloge, porche a pignon entre deux bannieres."""
    sol_autour(p, -19, -9, 19, 14); M = Maison(p, -16, 0, 16, 11, 1, (6, 5), pierre=1); M.toit("x"); p.box(-16, 6, -1, 16, 6, -1, "air")
    # le porche et le perron
    p.box(-5, 1, -5, 5, 1, -1, PF); degres(p, -3, 3, 1, -6); degres(p, -4, 4, 0, -6) if 0 else None; [p.box(a, 2, -5, a, 5, -5, PF) for a in (-5, 5)]; [p.box(a, 2, -4, a, 5, -1, "air") for a in (-5, 5)]; p.box(-5, 6, -5, 5, 6, -1, PM); p.box(-5, 6, -5, 5, 6, -5, po("x")); toit(p, -5, -5, 5, 0, 7, "z", jusqua=lambda v, h: v > -1, sans="1"); p.box(-4, 5, -5, -4, 5, -5, esc(PF, "west", True)); p.box(4, 5, -5, 4, 5, -5, esc(PF, "east", True)); drap(p, -5, 2, -6, "north", "ban_roue", 2, 4); drap(p, 4, 2, -6, "north", "ban_roue", 2, 4); p.set(0, 5, -3, LAP); [p.set(a, 1, -7, PF) for a in (-4, 4)]; [p.set(a, 2, -7, LAN) for a in (-4, 4)]; M.porte("n", 0, double=True)
    # les arcades, la grande carte, la sphere, les livres ; la galerie au-dessus
    for s in (-1, 1):
        p.box(*sorted((6*s, 17*s))[:1], 0, -4, sorted((6*s, 17*s))[1], 0, -1, DF); p.box(min(6*s, 17*s), 6, -4, max(6*s, 17*s), 6, -1, PF); [p.box(a*s, 1, -4, a*s, 5, -4, PF) for a in (6, 11, 12, 17)]; p.box(min(6*s, 17*s), 5, -4, max(6*s, 17*s), 5, -4, PF); [p.box(min(a*s, e*s), 1, -4, max(a*s, e*s), 4, -4, "air") for a, e in ((7, 10), (13, 16))]; [p.set(a*s, 5, -4, esc(PF, ("west" if (a in (7, 13)) == (s > 0) else "east"), True)) for a in (7, 10, 13, 16)]; [p.set(a*s, 5, -4, "air") for a in (8, 9, 14, 15)]; [p.set(a*s, 4, -2, LAP) for a in (8, 15)]; [p.set(a*s, 5, -2, "chain[axis=y]") for a in (8, 15)]
        for a in range(6, 18): p.set(a*s, 7, -4, BAR)
        [p.set(17*s, 7, b, BAR) for b in (-3, -2, -1)]; [(p.set(a*s, 7, -4, PF), p.set(a*s, 8, -4, LAN)) for a in (6, 11, 17)]; M.porte("n", 12*s, 1); [M.fen("n", a, 1) for a in ((8, 14) if s > 0 else (-9, -15))]
    dessin(p, 8, 2, -1, "north", "grande_carte", 4, 3); p.set(-8, 1, -2, "o:table_fort[facing=north]"); p.set(-8, 2, -2, ob("sphere_armillaire")); [p.set(a, y, -1, ob("etagere_livres_fort")) for a in (-10, -11, 14, 15) for y in (1, 2, 3)]; [M.fen("n", a, 0, 2, 2, volets=False, fleurs=False) for a in (-15,)]; [p.set(a, 1, -5, ob("tonneau_automne")) for a in (-7, 7, 12)]
    # le beffroi
    p.box(-3, 7, 0, 3, 18, 6, "air"); p.murs(-3, 12, 0, 3, 18, 6, PF); p.box(-3, 12, 0, 3, 12, 6, PM); [p.box(a, 12, b, a, 18, b, PF) for a in (-3, 3) for b in (0, 6)]; dessin(p, -1, 14, -1, "north", "cadran", 3, 3); dessin(p, -1, 14, 7, "south", "cadran", 3, 3); p.murs(-4, 19, -1, 4, 19, 7, po("x")); [p.box(a, 19, 0, a, 19, 6, po("z")) for a in (-4, 4)]; p.box(-3, 19, 0, 3, 19, 6, PM); p.murs(-4, 20, -1, 4, 20, 7, BAR); [p.box(a, 20, b, a, 23, b, po()) for a in (-3, 3) for b in (0, 6)]; p.murs(-3, 24, 0, 3, 24, 6, po("x")); t = croupe(p, -3, 0, 3, 6, 25, ov=1); p.set(0, 24, 3, PS); p.set(0, 23, 3, LAP); mat(p, 0, t, 3, 5)
    p.box(2, 7, 1, 2, 19, 1, "ladder[facing=west]") if 0 else p.box(2, 13, 5, 2, 19, 5, "ladder[facing=north]"); p.box(2, 7, 5, 2, 12, 5, "ladder[facing=north]"); p.box(2, 7, 6, 2, 12, 6, PF)
    # dedans : la grande salle et le bureau de la carte
    q = Piece(p, -15, 1, 15, 10, 1, 6, [("n", 0), ("n", 1)], [(a, b) for a in range(8, 16) for b in (9, 10)]); M.escalier(9, 10, "e", 0); q.foyer("s", -2, 3, "grande_roue"); q.ban("s", -6, "ban_cerf", 2, 3, 3); q.ban("s", 4, "ban_cerf", 2, 3, 3)
    [p.set(a, 2, 5, ob("table_carte_"+("d" if a % 2 else "g"))) for a in (-10, -9, -8, -7)] if 0 else grande_table(p, -10, 5, 2); q.tapis(-13, 3, -5, 7); q.suite("w", ["etagere_livres_fort", "etagere_livres_fort", "globe_fort", None, "coffre_tresor", "rouleaux_cartes"]); q.suite("n", ["banc_fort"]*2, 6); q.suite("e", ["etagere_livres_fort", "bureau_fort", "etagere_livres_fort"]); [q.m("n", u, "comptoir_fort", 1, 3) for u in (10, 11, 12, 13)]; q.poutres(5); [q.applique(c, u) for c in "ns" for u in range(-14, 15, 6)]
    q = Piece(p, -15, 1, 15, 10, 7, 5, [("n", 12), ("n", -12)], [(a, b) for a in range(8, 16) for b in (9, 10)]+[(a, b) for a in range(-4, 5) for b in range(0, 8)]); [p.set(a, 8, 9, BAR) for a in range(10, 14)]; i_carto(Piece(p, -15, 1, -5, 10, 7, 5, [("n", -12)]), "s"); q.suite("e", ["etagere_livres_fort", "coffre_tresor", None, "globe_fort"]); q.suite("s", ["ratelier_lances", "armure", "ratelier_lances"], -2); [M.fen("s", u, 1) for u in (-13, 6)]; [M.fen(c, b, e) for c in "ew" for b in (3, 7) for e in (0, 1)]
    cheminee(p, -2, 10, 7, M.faite+2, 2); cheminee(p, 13, 8, 12, M.faite+1, 2); auvent(p, 17, 20, 4, -2, 3, -1, True); [p.set(a, 1, -3, ob("cageot_"+n)) for a, n in ((18, "pommes"), (19, "courges"))]; [lampadaire(p, a, -8) for a in (-17, 17)]; piece(nom, p, 0, 2, 4, 3); piece(nom+" etage", p, 12, 8, 4, 3); piece(nom+" cartes", p, -12, 8, 3, 3)
def grande_table(p, a, b, n=3, y=None):
    """La grande table des cartes et ses fauteuils rouges."""
    y = (1 if y is None else y)
    y0 = next(k for k in range(1, 40) if p.get(a, k, b) <= 1 and p.get(a, k-1, b) > 1) if y == 1 else y
    for i in range(n): p.set(a+i*2+1, y0, b, ob("table_carte_g")); p.set(a+i*2, y0, b, ob("table_carte_d"))
    for i in range(n*2):
        for k, f in ((-1, "south"), (1, "north")): p.set(a+i, y0, b+k, ob("trone_capitaine", f)) if i % 2 == 0 else None
    p.set(a-1, y0, b, ob("trone_capitaine", "east")); p.set(a+n*2, y0, b, ob("trone_capitaine", "west"))
def halle(p, nom="halle"):
    """La halle du marche : le grand porche a pignon et sa roue, deux ailes basses en equerre, des boutiques derriere les auvents."""
    M = Maison(p, -6, 0, 6, 9, 0, (7,), mur=LS, sol="o:pave_automne"); t = M.toit("z", mur=LS); M.aile if 0 else None; M.ouvre("n", -4, 4, 1, 6); M.ouvre("s", -4, 4, 1, 6); [p.box(a, 1, b, a, 6, b, po("y", "miel")) for a in (-4, 4) for b in (0, 9)]; [p.set(a, 6, b, esc(PS, f, True)) for a, f in ((-3, "west"), (3, "east")) for b in (0, 9)]; [p.set(a, 5, b, esc(PS, f, True)) for a, f in ((-3, "west"), (3, "east")) for b in (0, 9)]; p.set(0, 10, -1, ob("grande_roue")); drap(p, -6, 3, -1, "north", "ban_cerf", 2, 3); drap(p, 5, 3, -1, "north", "ban_cerf", 2, 3); mat(p, 0, t+1, 0, 5); [p.set(a, 5, 4, LAP) for a in (-2, 2)]
    for s in (-1, 1):
        a0, a1 = sorted((s*6, s*20)); A = Maison(p, a0, 1, a1, 8, 0, (5,)); A.toit("x", sans="1" if s < 0 else "0"); L = [(8, 12), (14, 18)]
        for u, v in L: x0, x1 = sorted((u*s, v*s)); A.auvent("n", x0, x1, 4, 2); [p.set(x, 1, -1, ob("cageot_"+tire(["pommes", "courges", "legumes", "raisin", "pains"]))) for x in range(x0+1, x1)]; A.fen("n", x0+1, 0, 2, 2, volets=False, fleurs=False)
        A.porte("n", 13*s); q = Piece(p, a0+1, 2, a1-1, 7, 0, 5, [("n", 13*s)]); i_boutique(q, "s"); orne(q); piece(nom+" boutique "+str(s), p, 13*s, 1, 3); A.fen("s", 9*s, 0); A.fen("s", 15*s, 0); A.fen("e" if s > 0 else "w", 4, 0)
    q = Piece(p, -5, 1, 5, 8, 0, 7, [("n", 0), ("s", 0), ("n", 1), ("s", 1)]); [q.m(c, u, tire(["caisse_fort", "tonneau_fort", "cageot_pommes", "cageot_courges"])) for c in "ew" for u in (3, 4, 5, 6)]; piece(nom, p, 0, 1, 4)
if __name__ == "__main__":
    # un pre pour regarder les batiments de pres
    H[:] = 70; T[:] = o("herbe_feuilles"); U[:] = o("roc_gris"); WL[:] = 0; import json; L = sys.argv[1].split(","); k = 0
    VAR = [dict(w=4, d=8), dict(w=4, d=9, hs=(5, 5), auv=(-4, -1), porte=1, ban=True), dict(w=5, d=8, hs=(5, 5), ax="x", lucarne=True, balc=True, y=1), dict(w=5, d=8, ax="x", chem="w", auv=(1, 5), porte=-1), dict(w=4, d=9, hs=(5, 5), metier="boutique", ens="roue", auv=(-4, 4)), dict(w=6, d=10, hs=(5, 5), pierre=1, metier="caserne", balc=True)]
    for n in L: (lambda P_: [logis(P(k*60+i*18, 70, 0), "l", **v) for i, v in enumerate(VAR)] if n == "logis" else globals()[n](P_))(P(k*60, 70, 0)); k += 1
    finir()
    for n, (c, t, *r) in json.loads(sys.argv[2]).items(): vue(f"/tmp/a/{n}.png", c, t, *(r or (900, 560, 60)))
