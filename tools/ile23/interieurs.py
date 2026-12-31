"""Les interieurs de l'ile d'automne, d'apres les images : taverne, chambre, cuisine, boulangerie, forge, herboriste, caserne, cabinet du cartographe, entrepot...
Une Piece connait ses murs et la place prise : devant une porte ou un escalier, rien ne bouche le passage."""
from kit import *
PIECES = []
class Piece:
    def __init__(s, p, a0, b0, a1, b1, y, h=5, portes=(), gardes=(), haut=None):
        s.p, s.a0, s.b0, s.a1, s.b1, s.y, s.h = p, a0, b0, a1, b1, y, h; s.pris = set(gardes); s.gardes = set(gardes); s.murs_pris = set()
        PIECES.append(s)
        for c, u in portes:
            for k in range(3):
                for d in (0, 1) if k < 2 else (0,): s.pris.add(s.ou(c, u+d, k)[:2]); k == 0 and s.murs_pris.add((c, u+d))
    def ou(s, c, u, k=0): dx, dz, f = COTE[c]; return (u, s.b0+k if c == "n" else s.b1-k, OPP[f]) if c in "ns" else (s.a0+k if c == "w" else s.a1-k, u, OPP[f])
    def bornes(s, c): return (s.a0, s.a1) if c in "ns" else (s.b0, s.b1)
    def libre(s, a, b): return s.a0 <= a <= s.a1 and s.b0 <= b <= s.b1 and (a, b) not in s.pris
    def m(s, c, u, n, dy=1, k=0, prend=True, force=False):
        """Un meuble contre le mur c, tourne vers la piece."""
        a, b, f = s.ou(c, u, k)
        if prend and not force and not s.libre(a, b) or not prend and ((c, u) in s.murs_pris and dy > 1 or (a, b) in s.gardes): return False
        s.p.set(a, s.y+dy, b, (n if ":" in n or "[" in n or n in ("chest", "crafting_table", "grindstone", "anvil", "loom", "cartography_table") else "o:"+n)+("" if "[" in n else f"[facing={f}]" if n not in ("crafting_table", "cartography_table") else "")); prend and s.pris.add((a, b)); return True
    def suite(s, c, L, u0=None, dy=1):
        """Des meubles a la file le long d'un mur ; ce qui ne tient pas passe a la case suivante."""
        u, fin = s.bornes(c); u = u if u0 is None else u0
        for n in L:
            while u <= fin and not s.libre(*s.ou(c, u)[:2]): u += 1
            if u > fin: return
            s.m(c, u, n, dy) if n else None; u += 1
    def dessus(s, c, u, n, k=0, dy=2): a, b, f = s.ou(c, u, k); s.p.set(a, s.y+dy, b, ob(n, f))
    def tapis(s, a0, b0, a1, b1):
        for a in range(a0, a1+1):
            for b in range(b0, b1+1):
                if s.p.get(a, s.y+1, b) > 1: continue
                n, w, u, e = b == b0, a == a0, b == b1, a == a1; q = ("a", "north") if n and w else ("a", "east") if n and e else ("a", "south") if u and e else ("a", "west") if u and w else ("b", "north") if n else ("b", "east") if e else ("b", "south") if u else ("b", "west") if w else ("c", "north"); s.p.set(a, s.y+1, b, f"o:tapis_fort_{q[0]}[facing={q[1]}]")
    def poutres(s, pas=4, haut=None, lampes=True, ax=None):
        """Des poutres sombres sous le plafond, une lanterne pendue."""
        y = s.y+(haut or s.h-1); ax = ax or ("z" if s.a1-s.a0 >= s.b1-s.b0 else "x")
        L = range(s.a0+(s.a1-s.a0) % pas//2+1, s.a1, pas) if ax == "z" else range(s.b0+(s.b1-s.b0) % pas//2+1, s.b1, pas)
        for u in L:
            for v in range(s.b0 if ax == "z" else s.a0, (s.b1 if ax == "z" else s.a1)+1): c = (u, v) if ax == "z" else (v, u); s.p.get(c[0], y, c[1]) <= 1 and not any("escalier" in PAL[s.p.get(c[0], y-j, c[1])] and "o:pierre" not in PAL[s.p.get(c[0], y-j, c[1])] or "ladder" in PAL[s.p.get(c[0], y-j, c[1])] for j in (0, 1, 2, 3)) and s.p.set(c[0], y, c[1], po(ax))
            for v, w, f in ((s.b0, s.b0-1, "north"), (s.b1, s.b1+1, "south")) if ax == "z" else ((s.a0, s.a0-1, "west"), (s.a1, s.a1+1, "east")):   # une console sous chaque bout de poutre
                c, d = ((u, v), (u, w)) if ax == "z" else ((v, u), (w, u)); c not in s.gardes and s.p.get(c[0], y-1, c[1]) <= 1 and s.p.get(d[0], y-1, d[1]) > 2 and not PAL[s.p.get(d[0], y-1, d[1])].startswith("o:fenetre") and s.p.set(c[0], y-1, c[1], esc(PS, f, True))
        if lampes:
            for u in list(L)[::2] or [(s.a0+s.a1)//2]:
                a, b = (u, (s.b0+s.b1)//2) if ax == "z" else ((s.a0+s.a1)//2, u); s.p.set(a, y-1, b, LAP)
    def applique(s, c, u, y=3): a, b, f = s.ou(c, u); s.p.get(a, s.y+y, b) <= 1 and (a, b) not in s.gardes and (c, u) not in s.murs_pris and s.p.set(a, s.y+y, b, f"{LAM}[facing={f}]")
    def ban(s, c, u, nom, W, HH, y=2): a, b, f = s.ou(c, u); drap(s.p, a, s.y+y, b, f, nom, W, HH)
    def foyer(s, c, u, w=3, decor="grande_roue", haut=None):
        """Une cheminee de pierre dans la piece : le feu, la hotte en gradins, la roue au-dessus."""
        h = haut or s.h; p = s.p; u0, u1 = s.bornes(c); L = [v for v in sorted(range(u0+1, u1-w+1), key=lambda v: abs(v-u)) if not any(s.ou(c, v+i, k)[:2] in s.gardes or (c, v+i) in s.murs_pris for i in range(-1, w+1) for k in (0, 1, 2))]
        if not L: return
        u = L[0]
        for i in range(-1, w+1):
            for j in range(1, h):
                r = 1 if j < 4 else 0
                if not r and i in (-1, w): continue
                a, b, f = s.ou(c, u+i); inn = 0 <= i < w and j <= 2; p.set(a, s.y+j, b, "air" if inn else PF)
                if r and j < 4: a2, b2, _ = s.ou(c, u+i, 1); (i in (-1, w) and j < 3 or j == 3) and p.set(a2, s.y+j, b2, PF if j < 3 else esc(PF, OPP[f])); s.pris.add((a2, b2))
            s.pris.add(s.ou(c, u+i)[:2])
        for i in range(w): a, b, f = s.ou(c, u+i); p.set(a, s.y+1, b, f"campfire[facing={f},lit=true]" if w < 3 or i == w//2 else "o:foyer_forge[facing=%s]" % f if 0 else f"campfire[facing={f},lit=true]"); a, b, f = s.ou(c, u+i, 1); s.pris.add((a, b)); p.set(a, s.y, b, DF)
        if decor and h > 5: a, b, f = s.ou(c, u+w//2, 1); p.set(a, s.y+h-1 if h < 7 else s.y+5, b, ob(decor, f))
def fuit(x): return x
def i_taverne(q, comptoir="s", foyer="e", geant=False):
    p = q.p; u0, u1 = q.bornes(comptoir); L = u1-u0
    for u in range(u0, u1+1): ha(.75) and q.m(comptoir, u, tire(["etagere_bouteilles", "tonneau_fort", "tonneau_couche", "etagere_haute"]), 1); q.m(comptoir, u, tire(["etagere_bouteilles", "etagere_pots", "etagere_bouteilles"]), 2, 0, False); q.m(comptoir, u, "comptoir_fort", 1, 2) if u not in (u0,) and u-u0 < L else None
    for u in range(u0+1, u1, 2): q.m(comptoir, u, "tabouret_rouge", 1, 3); ha(.8) and q.dessus(comptoir, u, tire(["chopes_biere", "bougies", "chopes_biere", "repas"]), 2)
    a, b, f = q.ou(comptoir, (u0+u1)//2, 1); f1, f2 = q.bornes(foyer); q.foyer(foyer, (f1+f2)//2-1+(-1 if comptoir == "s" and foyer in "ew" else 0), 3)
    for a in range(q.a0+2, q.a1-1, 4):
        for b in range(q.b0+1, q.b1-1, 4):
            if all(q.libre(a+i, b+k) for i in range(-1, 3) for k in (-1, 0, 1)): p.set(a, q.y+1, b, ob("table_chemin", "north")); p.set(a+1, q.y+1, b, ob("table_chemin", "north")); p.set(a, q.y+2, b, tire([LAN, ob("repas"), ob("chopes_biere")])); p.set(a+1, q.y+2, b, ob(tire(["chopes_biere", "bougies", "repas"]))); [(p.set(a+i, q.y+1, b+k, ob("tabouret_fort")), q.pris.add((a+i, b+k))) for i in (0, 1) for k in (-1, 1)]; q.pris |= {(a, b), (a+1, b)}
    for a in range(q.a0+1, q.a1-1):   # les coins qui restent
        for b in range(q.b0+1, q.b1):
            if all(q.libre(a+i, b+k) for i in range(-1, 3) for k in (-1, 0, 1)) and all(q.libre(a+i, b) for i in (-1, 2)): tablee(p, a, b, 2, q.y+1, ha(.5)); q.pris |= {(a+i, b+k) for i in range(-1, 3) for k in (-1, 0, 1)}
    q.poutres(); [q.applique(c, u) for c in "nsew" for u in range(q.bornes(c)[0]+1, q.bornes(c)[1], 5)]
def i_chambre(q, lit="s", double=True, bureau=True):
    c = lit; u0, u1 = q.bornes(c); w = 2 if double else 1; u = next((u for u in range(u0+1, u1-w+1) if all(q.libre(*q.ou(c, u+i, k)[:2]) for i in range(-1, w+1) for k in range(3))), None)
    if u is not None:
        for i in range(w):
            for k, n in ((0, "lit_fort_tete"), (1, "lit_fort_pied")): a, b, f = q.ou(c, u+i, k); q.p.set(a, q.y+1, b, ob(n, f)); q.pris.add((a, b))
        for v in (u-1, u+w): q.m(c, v, "caisse_fort", 1) and q.p.set(*(lambda a, b, f: (a, q.y+2, b))(*q.ou(c, v)), LAN)
        q.ban(c, u, "ban_roue" if 0 else "ban_petite", 1, 2, 2) if w == 1 else [q.ban(c, u+i, "ban_petite", 1, 2, 2) for i in (0,)]; a, b, f = q.ou(c, u, 2); ha(.8) and q.libre(a, b) and (q.p.set(a, q.y+1, b, f"chest[facing={f}]" if 0 else "@chest"), q.pris.add((a, b)))
    L = ["armoire", None, "bureau_fort", "etagere_livres_fort", None, "tonneau_automne", "coffre_tresor" if ha(.2) else "caisse_fort"]; d = {"s": "nwe", "n": "swe", "e": "wns", "w": "ens"}[c]
    for e, items in zip(d, (["bureau_fort", "etagere_livres_fort", None, "commode"], ["armoire", None, "etagere_haute"], ["plante_haute", "caisse_fort"])): q.suite(e, items if ha(.9) else items[::-1])
    for (a, b) in list(q.pris): pass
    bu = [(a, b) for a in range(q.a0, q.a1+1) for b in range(q.b0, q.b1+1) if PAL[q.p.get(a, q.y+1, b)].startswith("o:bureau_fort")]
    for a, b in bu: q.p.set(a, q.y+2, b, ob(tire(["encrier", "livre_carte"])))
    m0, m1 = (q.a0+q.a1)//2, (q.b0+q.b1)//2; q.a1-q.a0 >= 5 and q.b1-q.b0 >= 5 and q.tapis(m0-1, m1-1, m0+2, m1+1); q.poutres()
def i_cuisine(q, c="s", foyer=None):
    q.suite(c, ["comptoir_fort", "evier_fort", "comptoir_fort", "etagere_haute", "tonneau_fort"]); u0, u1 = q.bornes(c)
    for u in range(u0, min(u1, u0+5)): q.m(c, u, tire(["etagere_pots", "poeles_cuivre", "jambons", "etagere_pots"]), 3, 0, False) if ha(.7) else None
    if foyer: f1, f2 = q.bornes(foyer); v = (f1+f2)//2-1; q.foyer(foyer, v, 2, None); a, b, f = q.ou(foyer, v, 0); q.p.set(a, q.y+2, b, "chain[axis=y]"); q.p.set(*(lambda a, b, f: (a, q.y+1, b))(*q.ou(foyer, v)), ob("marmite", f)); [q.p.set(*(lambda a, b, f: (a, q.y+4, b, ob("poeles_cuivre", f)))(*q.ou(foyer, v+i, 1))) for i in (0, 1) if q.h > 5]
    m0, m1 = (q.a0+q.a1)//2, (q.b0+q.b1)//2
    if all(q.libre(m0+i, m1+k) for i in (0, 1) for k in (-1, 0, 1)): q.p.set(m0, q.y+1, m1, ob("table_chemin")); q.p.set(m0+1, q.y+1, m1, ob("table_chemin")); q.p.set(m0, q.y+2, m1, ob("plateau_pain")); q.p.set(m0+1, q.y+2, m1, ob(tire(["repas", "coupe_fruits", "vase_fleurs"]))); [(q.p.set(m0+i, q.y+1, m1+k, ob("tabouret_fort")), q.pris.add((m0+i, m1+k))) for i in (0, 1) for k in (-1, 1)]; q.pris |= {(m0, m1), (m0+1, m1)}
    d = [e for e in "nwes" if e not in (c, foyer)]; q.suite(d[0], ["panier_ble", "cageot_legumes", None, "sacs_farine"]); len(d) > 1 and q.suite(d[-1], ["etagere_pain", "cageot_courges", None, "tonneau_fort"]); q.poutres()
def i_logis(q, c="s", foyer="e"): i_cuisine(q, c, foyer); [q.applique(e, u) for e in "nsew" for u in (q.bornes(e)[0]+1, q.bornes(e)[1]-1)]
def i_boulanger(q, c="s"):
    u0, u1 = q.bornes(c); v = (u0+u1)//2; a, b, f = q.ou(c, v); q.p.set(a, q.y+1, b, ob("four_pain", f)); [q.pris.add(q.ou(c, v+i, k)[:2]) for i in (-1, 0, 1) for k in (0, 1)]; [q.p.box(*(lambda A, B: (min(A[0], B[0]), q.y+j, min(A[1], B[1]), max(A[0], B[0]), q.y+j, max(A[1], B[1])))(q.ou(c, v-(1 if j < 4 else 0)), q.ou(c, v+(1 if j < 4 else 0))), PF) for j in range(3, q.h)]
    q.suite(c, ["etagere_pain", "etagere_pain", "etagere_pain", "etagere_haute", "sacs_farine", "panier_ble", "etagere_pain"]); [q.m(c, u, "etagere_pain", 2, 0, False) for u in range(u0, u1+1) if abs(u-v) > 1]; m0, m1 = (q.a0+q.a1)//2, (q.b0+q.b1)//2+(1 if c == "s" else -1)
    if q.libre(m0, m1): q.p.set(m0, q.y+1, m1, ob("table_boulanger")); q.pris.add((m0, m1))
    for e in "we": q.suite(e, ["vitrine_gateaux", "comptoir_vitrine", "vitrine_gateaux", None, "sacs_farine", "tonneau_fort"] if e == "w" else ["sacs_farine", "panier_ble", "cageot_pains", None, "tonneau_fort"])
    q.poutres(); q.applique("w", q.b0+1); q.applique("e", q.b0+1)
def i_forge(q, c="s"):
    u0, u1 = q.bornes(c); v = (u0+u1)//2; p = q.p
    for i in range(-2, 3):
        for j in range(1, q.h+3):
            L = 2 if j < 4 else 1 if j < 6 else 0
            if abs(i) > L: continue
            for k in (0, 1) if j < 4 else (0,): a, b, f = q.ou(c, v+i, k); p.set(a, q.y+j, b, "air" if abs(i) < 2 and j in (2,) and k == 1 or abs(i) < 2 and j == 2 else PF); q.pris.add((a, b))
    for i in (-1, 0, 1): a, b, f = q.ou(c, v+i, 1); p.set(a, q.y+1, b, ob("foyer_forge", f)); a, b, f = q.ou(c, v+i, 0); p.set(a, q.y+1, b, ob("foyer_forge", f))
    a, b, f = q.ou(c, v, 4); p.set(a, q.y, b, DF); q.libre(a, b) and (p.set(a, q.y+1, b, "anvil[facing=east]"), q.pris.add((a, b))); q.m(c, v-3, "soufflet"); q.m(c, v+3, "bac_charbon"); q.suite("w", ["etabli_fort", "lingots", "bac_charbon", None, "meule_grande", "tonneau_fort"]); q.suite("e", ["meule_grande", None, "caisse_fort", "etabli_fort", "lingots", "ratelier_lances"]); [q.m(e, u, "ratelier_outils", 3, 0, False) for e in "we" for u in range(q.b0+1, q.b1, 2)]; q.poutres()
def i_herbo(q, c="s"):
    u0, u1 = q.bornes(c)
    for u in range(u0, u1+1): q.m(c, u, tire(["etagere_potions", "etagere_pots", "etagere_potions", "etagere_haute"])); q.m(c, u, tire(["etagere_potions", "etagere_pots"]), 2, 0, False); q.m(c, u, "bouquet_seche", 4, 0, False) if q.h > 4 else 0
    v = (u0+u1)//2; [q.m(c, v+i, "bureau_fort", 1, 2) for i in (-1, 0, 1)]; [q.dessus(c, v+i, n, 2) for i, n in ((-1, "mortier"), (0, "livre_ouvert"), (1, "alambic"))]; q.suite("w", ["plante_haute", "tonneau_automne", "table_fort", None, "cageot_legumes"]); q.suite("e", ["tonneau_fort", "plante_haute", None, "etagere_pots", "tonneau_automne"]); [q.m(e, u, "bouquet_seche", 3, 0, False) for e in "we" for u in range(q.b0+1, q.b1, 2)]
    m0, m1 = (q.a0+q.a1)//2, (q.b0+q.b1)//2; q.tapis(m0-1, m1-1, m0+1, m1); q.poutres()
def i_boutique(q, c="s", L=("tissus", "pots", "colis", "livres")):
    u0, u1 = q.bornes(c)
    for u in range(u0, u1+1): n = "etagere_"+tire(L); q.m(c, u, n); q.m(c, u, "etagere_"+tire(L), 2, 0, False)
    [q.m(c, u, "comptoir_fort", 1, 2) for u in range(u0+1, u1)]; q.dessus(c, u0+1, "balance", 2); q.dessus(c, u1-1, "encrier", 2); q.suite("w", ["caisse_fort", "tonneau_fort", "cageot_pommes", None, "rouleaux", "colis"]); q.suite("e", ["colis", "caisse_fort", None, "presentoir_pomme", "tonneau_fort"]); q.poutres(); q.applique("w", q.b0+2); q.applique("e", q.b0+2)
def i_carto(q, c="s"):
    u0, u1 = q.bornes(c); v = (u0+u1)//2-1; a, b, f = q.ou(c, v); drap(q.p, a, q.y+2, b, f, "grande_carte", 4, 3)
    for u in range(u0, u1+1): q.m(c, u, "etagere_livres_fort" if ha(.7) else "rouleaux_cartes"); (u < v or u > v+3) and [q.m(c, u, "etagere_livres_fort", j, 0, False) for j in (2, 3)]
    for i, n in enumerate(("livre_carte", "sphere_armillaire", "encrier")): q.m(c, v+i, "bureau_fort", 1, 3); q.dessus(c, v+i, n, 3)
    q.m(c, v+1, "tabouret_rouge", 1, 2); q.suite("w", ["globe_fort", "rouleaux_cartes", "etagere_livres_fort", "etagere_livres_fort", None, "longue_vue_or"]); q.suite("e", ["etagere_livres_fort", "coffre_tresor", None, "etagere_livres_fort", "globe_fort"]); m1 = (q.b0+q.b1)//2; q.tapis(v-1, m1-2, v+4, m1+1); q.poutres()
def i_caserne(q, murs="we", outils="s"):
    """Des lits superposes le long des murs, des rateliers, un long tapis."""
    for c in murs:
        u0, u1 = q.bornes(c)
        for u in range(u0+1, u1, 3):
            if all(q.libre(*q.ou(c, u, k)[:2]) for k in (0, 1, 2)):
                for k, n in ((0, "tete"), (1, "pied")): a, b, f = q.ou(c, u, k); q.p.set(a, q.y+1, b, ob("lit_fort_"+n, f)); q.p.set(a, q.y+3, b, ob("lit_haut_"+n, f)); q.pris.add((a, b))
                if q.m(c, u+1, tire(["caisse_fort", "tonneau_fort"])): a, b, f = q.ou(c, u+1, 1); q.libre(a, b) and ([q.p.set(a, q.y+j, b, ob("caisse_fort", f)) for j in (1,)], q.pris.add((a, b)))
    q.suite(outils, ["ratelier_lances", "caisse_fort", "ratelier_lances", None, None, "armure", "ratelier_lances"]); u0, u1 = q.bornes(outils); [q.m(outils, u, "etagere_casques", 3, 0, False) for u in range(u0+1, u1, 3)]; a = (q.a0+q.a1)//2; q.tapis(a-1, q.b0+2, a+1, q.b1-2); q.poutres(5)
def i_entrepot(q, c="s"):
    for e in "nsew":
        u0, u1 = q.bornes(e)
        for u in range(u0, u1+1):
            if ha(.8) and q.m(e, u, tire(["caisse_fort", "tonneau_fort", "tonneau_couche", "caisse_fort", "colis", "etagere_haute", "cageot_poissons", "sacs_farine"])):
                a, b, f = q.ou(e, u); PAL[q.p.get(a, q.y+1, b)].startswith(("o:caisse_fort", "o:tonneau_fort")) and ha(.6) and q.p.set(a, q.y+2, b, ob(tire(["caisse_fort", "tonneau_fort", "cageot_pommes", "cordage"]), f))
    m0, m1 = (q.a0+q.a1)//2, (q.b0+q.b1)//2; [(q.p.set(m0+i, q.y+1, m1, ob("bureau_fort")), q.pris.add((m0+i, m1)), q.p.set(m0+i, q.y+2, m1, n)) for i, n in ((0, ob("livre_carte")), (1, LAN), (2, ob("tas_livres"))) if q.libre(m0+i, m1)]; q.poutres()
def garnir(q):
    """Aucun mur nu, aucune grande salle vide : des caisses, des etageres, des cadres, des bannieres, et une table au milieu quand il reste de la place."""
    p, y, th = q.p, q.y, getattr(q, "theme", None); nom = lambda v: PAL[v]; vide = lambda a, b, j=1: p.get(a, y+j, b) <= 1; dur = lambda a, b, j: p.get(a, y+j, b) > 2 and not re.search("fenetre|verre|_door|fence|herse|escalier|dalle|glass|porte", nom(p.get(a, y+j, b)))
    bas = th or ["caisse_fort", "tonneau_fort", "etagere_haute", "etagere_livres_fort", "plante_haute", "commode", "banc_fort", "sacs_farine", "cageot_pommes", "rouleaux_cartes", "tonneau_couche", "etagere_pots", "cageot_courges", "tas_bois"]; pres_porte = set()
    for a in range(q.a0-1, q.a1+2):
        for b in range(q.b0-1, q.b1+2):
            if any("_door" in nom(p.get(a, y+j, b)) or "ladder" in nom(p.get(a, y+j, b)) for j in (1, 2)) or (a in (q.a0-1, q.a1+1) or b in (q.b0-1, q.b1+1)) and p.get(a, y+1, b) <= 1 and p.get(a, y+2, b) <= 1: pres_porte |= {(a+i, b+k) for i in (-1, 0, 1) for k in (-1, 0, 1)} | {(a+i, b) for i in (-2, 2)} | {(a, b+k) for k in (-2, 2)}
            if q.a0 <= a <= q.a1 and q.b0 <= b <= q.b1 and ("escalier" in nom(p.get(a, y+1, b)) or p.get(a, y, b) <= 1 or "escalier" in nom(p.get(a, y, b))): pres_porte |= {(a+i, b+k) for i in range(-3, 4) for k in range(-3, 4)}
    for c in "nsew":
        u0, u1 = q.bornes(c)
        for u in range(u0, u1+1):
            a, b, f = q.ou(c, u); e, d, _ = q.ou(c, u, -1)
            if (a, b) in pres_porte or (a, b) in q.gardes or p.get(a, y, b) <= 1: continue
            if q.libre(a, b) and vide(a, b) and vide(a, b, 2) and dur(e, d, 1) and ha(.62):
                n = tire(bas); p.set(a, y+1, b, ob(n, f)); q.pris.add((a, b))
                if n in ("caisse_fort", "tonneau_fort", "commode") and ha(.5) and dur(e, d, 2): p.set(a, y+2, b, tire([ob("tas_livres", f), ob("bougies", f), LAN, ob("cageot_"+tire(["pommes", "legumes", "raisin"]), f), ob("caisse_fort", f), ob("chopes_biere", f)]))
            if q.h >= 5 and vide(a, b, 3) and dur(e, d, 3):
                r = RK.random()
                if r < .10 and vide(a, b, 2) and dur(e, d, 2): drap(p, a, y+2, b, f, tire(["ban_petite", "ban_petite", "ban_ancre"]), 1, 2)
                elif r < .42: p.set(a, y+3, b, f"{LAM}[facing={f}]" if r < .17 else ob(tire(["bouclier_roue", "filet_corde", "tableau_marine", "tableau_paysage", "etagere_casques", "trophee_cerf", "cadre_hache", "jambons", "bouquet_seche", "poeles_cuivre"]), f))
    n = 0; L = [(a, b) for a in range(q.a0+2, q.a1-2) for b in range(q.b0+2, q.b1-1)]; RK.shuffle(L)
    for a, b in L:
        if n >= max(1, (q.a1-q.a0)*(q.b1-q.b0)//60): break
        z = [(a+i, b+k) for i in range(-2, 4) for k in range(-2, 3)]
        if not all(q.libre(*w) and vide(*w) and vide(w[0], w[1], 2) and w not in q.gardes and w not in pres_porte and p.get(w[0], y, w[1]) > 1 for w in z): continue
        n += 1; r = RK.random()
        if r < .55: [(p.set(a+i, y+1, b, ob("table_chemin")), p.set(a+i, y+2, b, tire([ob("repas"), ob("chopes_biere"), ob("bougies"), ob("coupe_fruits"), LAN])), [p.set(a+i, y+1, b+k, ob("tabouret_fort" if r < .3 else "chaise_fort", "south" if k < 0 else "north")) for k in (-1, 1)]) for i in (0, 1)]
        elif r < .8: [p.set(a+i, y+1, b+k, ob(tire(["caisse_fort", "tonneau_fort", "caisse_fort", "sacs_farine"]), tire(NSEW))) for i in (0, 1) for k in (0, 1)]; p.set(a, y+2, b, ob("caisse_fort")) if ha(.6) else p.set(a, y+2, b, LAN)
        else: p.set(a, y+1, b, ob("trone_capitaine", "east")); p.set(a+1, y+1, b, ob("table_fort")); p.set(a+1, y+2, b, ob("bougies")); p.set(a+2, y+1, b, ob("trone_capitaine", "west")) if q.libre(a+2, b) else None
        q.pris |= {(a+i, b+k) for i in range(-1, 3) for k in (-1, 0, 1)}
    # pas de place pour une table : un grand tapis, qui ne gene pas le passage
    tap = any("tapis" in nom(p.get(a, y+1, b)) for a in range(q.a0, q.a1+1) for b in range(q.b0, q.b1+1))
    if n == 0 and not tap:
        sol = lambda a, b: vide(a, b) and vide(a, b, 2) and p.get(a, y, b) > 1 and not re.search("escalier|dalle|farmland|water", nom(p.get(a, y, b))) and not any("_door" in nom(p.get(a+i, y+1, b+k)) for i in (-1, 0, 1) for k in (-1, 0, 1)); best = (0,)
        for a in range(q.a0, q.a1+1):
            for b in range(q.b0, q.b1+1):
                for L in range(7, 2, -1):
                    for W in range(5, 2, -1):
                        if L*W > best[0] and a+L-1 <= q.a1 and b+W-1 <= q.b1 and all(sol(a+i, b+k) for i in range(L) for k in range(W)): best = (L*W, a, b, a+L-1, b+W-1)
        best[0] >= 12 and q.tapis(*best[1:])
def orne(q):
    """Un peu de vie partout : filets, tonneaux dans les coins."""
    for a, b, f in ((q.a0, q.b0, "south"), (q.a1, q.b0, "south"), (q.a0, q.b1, "north"), (q.a1, q.b1, "north")): q.libre(a, b) and ha(.6) and q.p.get(a, q.y+1, b) <= 1 and (q.p.set(a, q.y+1, b, ob(tire(["tonneau_fort", "caisse_fort", "plante_haute", "cordage"]), f)), q.pris.add((a, b)))
