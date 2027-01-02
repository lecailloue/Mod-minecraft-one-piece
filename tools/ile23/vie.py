"""La vie des rues de l'ile d'automne : la place du marche, les quais, les bords des rues, les jardins, les cotes de la grande salle ; et les postes des habitants et des betes."""
import json
from cour import *
RV = np.random.default_rng(2399); hv = lambda q=.5: RV.random() < q; tv = lambda L: L[int(RV.integers(len(L)))]
PAVES = [pid("o:pave_feuilles"), pid("o:pave_automne"), pid(DF), pid("o:terre_automne")]; HERBES = [pid("o:"+q) for q in ("herbe_feuilles", "herbe_automne", "herbe_or", "litiere_orange", "litiere_rouge")]
TOUT = PAVES+HERBES; POSTES, BETES = [], []   # (qui, x, y, z, rayon)
def habite(qui, x, y, z, r=6): POSTES.append((qui, x, y, z, r))
def bete(qui, x, y, z, r=6): BETES.append((qui, x, y, z, r))
RESERVE = np.zeros((N, N), bool); RESERVE[-10-X0:-1-X0, 404-Z0:414-Z0] = True   # l'arrivee des voyageurs, sur le quai
def vide(p, a, b, h=3, sol=None):
    """Cette case est-elle libre, sur un sol plat a la hauteur du crayon ?"""
    x, z = p.at(a, b); i, k = x-X0, z-Z0; return H[i, k] == p.y and not RESERVE[i, k] and not DEMI[i, k] and (V[i, k, p.y+1-Y0:p.y+1+h-Y0] <= 1).all() and (sol is None or T[i, k] in sol) and V[i, k, p.y-Y0] != 1 and WL[i, k] == 0
def porte_pres(p, a, b, r=2, prof=4): return any("_door" in PAL[p.get(a+i, 1, b+k)] or "_door" in PAL[p.get(a+i, 2, b+k)] for i in range(-r, r+1) for k in range(-1, prof+1))
def place(p, L):
    """Une liste (a, b, nom, cote[, hauteur]) : chacun se pose si la place est libre."""
    for a, b, n, f, *y in L: y = y[0] if y else 1; p.get(a, y, b) <= 1 and p.set(a, y, b, n if n[:2] == "o:" or "[" in n or n == "barrier" else ob(n, f))
def tirer(n): return ob(n, tv(NSEW))
def charette(p, a, b, n, f="east"):
    """Une charrette d'un seul modele ; f : vers ou pointent ses brancards. Deux cases invisibles l'arretent devant et derriere."""
    dx, dz = {"north": (0, 1), "south": (0, -1), "east": (-1, 0), "west": (1, 0)}[f]; p.set(a, 1, b, ob("charrette_"+n, f)); [p.libre(a+dx*k, 1, b+dz*k, "barrier") for k in (1,)]
def bac(p, a, b, genre="petit", c=0, bancs=True):
    """Un arbre de ville dans son bac de pierre, des bancs autour."""
    for i in range(-1, 2):
        for k in range(-1, 2): p.set(a+i, 1, b+k, "o:herbe_feuilles" if i == k == 0 else PF if i and k else dal(PF)); i == k == 0 or (not (i and k) or p.set(a+i, 2, b+k, "o:"+tv(["fleurs_braise", "touffe_or", "fleurs_corail"])))
    poser_arbre(p, a, b, genre, c, y=1); bancs and [vide(p, a+i, b+k) and p.set(a+i, 1, b+k, ob("banc_rue", f)) for i, k, f in ((0, -2, "north"), (0, 2, "south"))]
def garlande(p, a0, a1, y, b, ax="x", n="fanions_automne"):
    for a in range(a0, a1+1): t = abs(2*(a-a0)/(max(1, a1-a0))-1); yy = y+(1 if t > .72 else 0)-(1 if t < .28 else 0); (p.libre(a, yy, b, ob(n, "north")) if ax == "x" else p.libre(b, yy, a, ob(n, "east")))
def oriflamme(p, a, b, h=3, c="rouge", f="north"): p.set(a, 1, b, "o:poteau_socle[facing=north]"); p.box(a, 2, b, a, h, b, "o:poteau_fin[facing=north]"); p.set(a, h+1, b, ob("oriflamme_"+c, f))
def boutique(p, L, arriere=("caisse_fort", "tonneau_fort", "cageot_pommes", "sacs_farine", "caisse_fort")):
    """Un etal du marche garni de vraies marchandises ; la facade vers -b, centree sur a = 0."""
    etal(p, -2, 0, 5, 3); [p.set(a, 1, 0, ob("etalage_"+n)) for a, n in zip((-1, 0, 1), L)]; [p.set(a, 1, 2, ob(tv(arriere), tv(NSEW))) for a in (-1, 1)]; hv(.6) and p.set(tv((-1, 1)), 2, 2, ob(tv(["cageot_raisin", "cageot_courges", "caisse_fort", "panier_linge"]), "south"))
def cargaison(p, a, b, w=3, d=3, h=3):
    """Une pile de marchandises sur le quai : plus haute au milieu, jamais droite."""
    for i in range(w):
        for k in range(d):
            e = min(i, w-1-i, k, d-1-k); m = h-(1 if e == 0 else 0)-int(RV.integers(0, 2))
            for y in range(1, max(1, m)+1):
                if y > 1 and not any(q in PAL[p.get(a+i, y-1, b+k)] for q in ("caisse", "couche", "tonneau_fort")): break
                p.libre(a+i, y, b+k, ob(tv(["caisse_fort", "caisses_bachees", "tonneau_fort", "caisse_fort", "tonneau_couche"] if y < m else ["caisses_bachees", "ballots", "tonneau_fort", "voile_pliee", "cageot_poissons", "cordage" if 0 else "caisse_fort"]), tv(NSEW)))
# ------------------------------------------------------------------ les petites scenes du bord des rues : (largeur, profondeur, contre un mur, objets) ; b = 0 cote rue, le fond contre les maisons
N_, S_, E_, O_ = "north", "south", "east", "west"
SCENES = [
    (4, 1, 0, [(0, 0, "tonneau_automne", N_), (1, 0, "banc_rue", N_), (2, 0, "banc_rue", N_), (3, 0, "tonneau_automne", N_)]), (3, 1, 0, [(0, 0, "jardiniere_automne", N_), (1, 0, "banc_rue", N_), (2, 0, "jardiniere_automne", N_)]),
    (3, 1, 0, [(0, 0, "tonneau_fort", N_), (1, 0, "tonneau_fort", E_), (2, 0, "caisse_fort", N_), (0, 0, "tonneau_couche", N_, 2), (2, 0, "cageot_pommes", N_, 2)]), (3, 1, 0, [(0, 0, "caisses_bachees", N_), (1, 0, "ballots", N_), (2, 0, "panier_linge", N_)]),
    (4, 1, 0, [(0, 0, "bottes_foin", N_), (1, 0, "botte_foin", N_), (2, 0, "brouette_foin", O_)]), (4, 1, 0, [(0, 0, "brouette_courges", E_), (2, 0, "cageot_courges", N_), (3, 0, "cageot_courges", N_), (3, 0, "cageot_pommes", N_, 2)]),
    (4, 2, 0, [("charrette", 1, 1, "foin", O_)]), (4, 2, 0, [("charrette", 1, 1, "courges", O_)]), (4, 2, 0, [("charrette", 2, 1, "marchandises", E_)]), (4, 2, 0, [("charrette", 2, 1, "tonneaux", E_)]), (4, 2, 0, [("charrette", 1, 1, "fleurs", O_)]), (4, 2, 0, [("charrette", 2, 1, "vide", E_)]),
    (3, 1, 0, [(0, 0, "pompe_rue", N_), (1, 0, "tonneau_pluie", N_), (2, 0, "seau", N_)]), (3, 1, 0, [(0, 0, "tabouret_fort", N_), (1, 0, "table_damier", N_), (2, 0, "tabouret_fort", N_)]), (3, 1, 0, [(0, 0, "tabouret_rouge", N_), (1, 0, "table_cartes_jeu", N_), (2, 0, "tabouret_rouge", N_)]),
    (4, 1, 0, [(0, 0, "tas_bois", N_), (1, 0, "tas_bois", N_), (0, 0, "rondins", N_, 2), (1, 0, "tas_bois", N_, 2), (2, 0, "billot_hache", N_), (3, 0, "planches_pile", N_)]), (4, 1, 0, [(1, 0, "treteau_scie", N_), (3, 0, "planches_pile", N_)]),
    (3, 1, 0, [(0, 0, "cage_poules", N_), (1, 0, "botte_foin", E_), (2, 0, "cage_poules", N_), (0, 0, "cage_poules", N_, 2)]), (4, 1, 0, [(0, 0, "caisse_fort", N_), (1, 0, "etalage_poteries", N_), (2, 0, "etalage_poteries", N_), (3, 0, "tonneau_epees", N_)]),
    (4, 1, 0, [(0, 0, "mannequin_robe", N_), (1, 0, "etalage_tissus", N_), (2, 0, "etalage_chapeaux", N_), (3, 0, "ballots", N_)]), (4, 1, 0, [(0, 0, "ardoise_menu", N_), (1, 0, "etalage_fromages", N_), (2, 0, "etalage_fromages", N_), (3, 0, "bidon_lait", N_)]), (4, 1, 0, [(0, 0, "jardiniere_automne", N_), (1, 0, "etalage_fleurs", N_), (2, 0, "etalage_fleurs", N_), (3, 0, "tonneau_automne", N_)]),
    (3, 1, 0, [(0, 0, "etalage_jouets", N_), (1, 0, "etalage_babioles", N_), (2, 0, "tabouret_fort", N_)]), (2, 1, 0, [(0, 0, "chevalet", N_), (1, 0, "tabouret_fort", N_)]), (3, 1, 0, [(0, 0, "abreuvoir", N_), (1, 0, "botte_foin", N_), (2, 0, "seau", N_)]), (3, 1, 0, [(0, 0, "baquet_pommes", N_), (1, 0, "tonneau_fort", N_), (2, 0, "cageot_pommes", N_)]),
    (5, 1, 0, [(0, 0, "o:poteau_fin[facing=north]", N_), (0, 0, "o:poteau_fin[facing=north]", N_, 2), (4, 0, "o:poteau_fin[facing=north]", N_), (4, 0, "o:poteau_fin[facing=north]", N_, 2), (1, 0, "linge_automne", N_, 2), (2, 0, "linge_automne", N_, 2), (3, 0, "linge_automne", N_, 2), (2, 0, "panier_linge", N_)]), (2, 1, 0, [(0, 0, "niche", N_), (1, 0, "tonneau_pluie", N_)]),
    (3, 1, 0, [(0, 0, "sacs_farine", N_), (1, 0, "sacs_farine", E_), (2, 0, "cageot_pains", N_)]), (3, 1, 0, [(0, 0, "meule_grande", N_), (2, 0, "caisse_fort", N_), (2, 0, "panier_linge", N_, 2)])]
PORTS = [(3, 1, 0, [(0, 0, "casiers_homard", N_), (1, 0, "casiers_homard", E_), (2, 0, "bouees", N_)]), (3, 1, 0, [(0, 0, "tas_filet", N_), (1, 0, "tonneau_fort", N_), (2, 0, "cageot_poissons", N_)]), (3, 1, 0, [(0, 0, "sechoir_poissons", N_), (1, 0, "sechoir_poissons", N_), (2, 0, "cageot_poissons", N_)]), (3, 1, 0, [(0, 0, "voile_pliee", N_), (1, 0, "rouleau_corde", N_), (2, 0, "caisses_bachees", N_)]), (4, 1, 0, [(0, 0, "ardoise_menu", N_), (1, 0, "etalage_poissons", N_), (2, 0, "etalage_poissons", N_), (3, 0, "cageot_poissons", N_)])]
def rue(y, x0, z0, x1, z1, ax="x", serre=(1, 3), S=SCENES, cotes=(1, 1), prof=2, sol=PAVES):
    """Garnit les deux bords d'une rue (un rectangle pave) : des scenes toutes differentes, jamais devant une porte ; le milieu reste libre."""
    ordre = []; n = 0; L = (x1-x0 if ax == "x" else z1-z0)+1
    for s in (0, 1):
        if not cotes[s]: continue
        t = int(RV.integers(0, 3))
        while t < L-2:
            if not ordre: ordre = list(RV.permutation(len(S)))
            fait = False
            for j in range(min(7, len(ordre))):
                w, d, mur, objs = S[ordre[j]]
                if d > prof or t+w > L: continue
                # le crayon de la scene : a le long de la rue, b vers les maisons
                if ax == "x": p = P(x0+t+(w-1 if s == 0 else 0), y, z0+d-1 if s == 0 else z1-d+1, 2 if s == 0 else 0)
                else: p = P(x0+d-1 if s == 0 else x1-d+1, y, z0+t+(0 if s == 0 else w-1), 1 if s == 0 else 3)
                if all(vide(p, a, b, 3, sol) for a in range(-1 if t else 0, w+(1 if t+w < L else 0)) for b in range(d)) and not any(porte_pres(p, a, d-1, 1) for a in range(w)) and all(vide(p, a, -1, 2) for a in range(w)):
                    for o in objs:
                        if o[0] == "charrette": charette(p, o[1], o[2], o[3], o[4])
                        else: place(p, [o])
                    ordre.pop(j); fait = True; n += 1; t += w+int(RV.integers(*serre)); break
            if not fait: t += 1
    return n
def contre_murs(y, x0, z0, x1, z1, k=.16):
    """Un objet pose ici et la contre les murs des maisons : balai, echelle, tonneau d'eau, jardiniere, bois."""
    q = (slice(x0-X0, x1+1-X0), slice(z0-Z0, z1+1-Z0)); n = 0; murs_ = {pid(m) for m in (PF, PFM, TC, LS, PS, DF)} | {i for i, m in enumerate(PAL) if m.startswith("o:poutre_")}; L = ["tonneau_pluie", "tas_bois", "caisse_fort", "tonneau_automne", "jardiniere_automne", "sacs_farine", "tonneau_fort", "bidon_lait", "cageot_legumes", "panier_linge", "botte_foin", "pot" if 0 else "billot_hache"]; M_ = ["balai_seau", "echelle_mur", "pelle_mur", "balai_seau", "rames_mur" if y < 68 else "echelle_mur"]
    for i, j in RV.permutation(np.argwhere(H[q] == y)):
        x, z = int(i)+x0, int(j)+z0; p = P(x, y, z)
        if RV.random() > k or not vide(p, 0, 0, 3, PAVES+HERBES): continue
        for r, (dx, dz) in enumerate(((0, 1), (-1, 0), (0, -1), (1, 0))):   # le mur est derriere (b = +1 apres rotation)
            if all(V[x+dx-X0, z+dz-Z0, y+h-Y0] in murs_ for h in (1, 2)) and all(vide(P(x-dx, y, z-dz), 0, 0, 2) for _ in (0,)):
                q_ = P(x, y, z, r)
                if porte_pres(q_, 0, 0, 2, 2) or any(V[x+a-X0, z+b-Z0, y+1-Y0] > 1 and abs(a)+abs(b) < 3 and V[x+a-X0, z+b-Z0, y+1-Y0] not in murs_ for a in range(-2, 3) for b in range(-2, 3)): break
                if hv(.42): q_.set(0, 1, 0, ob(tv(M_)))
                else: o = tv(L); q_.set(0, 1, 0, ob(o)); o in ("tas_bois", "caisse_fort") and q_.set(0, 2, 0, ob(tv(["rondins", "cageot_pommes", "panier_linge"])))
                n += 1; break
    return n
def au_dessus(y, x0, x1, z0, z1, ax="x", pas=11, h=(5, 6)):
    """Du linge et des fanions tendus d'une maison a l'autre, par-dessus la rue."""
    n = 0; t = (x0 if ax == "x" else z0)+4
    while t < (x1 if ax == "x" else z1):
        bon = False
        for yy in h:
            c0, c1 = (z0, z1) if ax == "x" else (x0, x1); g = lambda c: int(V[t-X0, c-Z0, y+yy-Y0]) if ax == "x" else int(V[c-X0, t-Z0, y+yy-Y0]); m = (c0+c1)//2; a = m; b = m
            while m-a < 9 and g(a) <= 1: a -= 1
            while b-m < 9 and g(b) <= 1: b += 1
            if m-a < 9 and b-m < 9 and b-a > 5 and all("feuilles" not in PAL[g(c)] and "auvent" not in PAL[g(c)] for c in (a, b)):
                P_ = P(0, y, 0); N_O = tv(["fanions_automne", "linge_automne", "fanions_automne"])
                for c in range(a+1, b): P_.libre(t, yy, c, ob(N_O, "east")) if ax == "x" else P_.libre(c, yy, t, ob(N_O, "north"))
                n += 1; bon = True; break
        t += pas if bon else 2
    return n
def jardins(y, x0, z0, x1, z1, n=12, L=None):
    """Les coins d'herbe entre les maisons : un potager et son epouvantail, des ruches, un poulailler, du linge, un feu et ses bancs."""
    L = L or ["potager", "poules", "linge", "ruches", "feu", "potager", "foin", "table"]; fait = 0
    for i, j in RV.permutation(np.argwhere(np.isin(T[x0-X0:x1+1-X0, z0-Z0:z1+1-Z0], HERBES))):
        if fait >= n: break
        x, z = int(i)+x0, int(j)+z0; p = P(x, y, z); k = L[fait % len(L)]; w, d = {"potager": (7, 5), "poules": (6, 4), "linge": (6, 3), "ruches": (5, 3), "feu": (5, 5), "foin": (5, 4), "table": (5, 4), "enclos": (8, 7)}[k]
        if not all(vide(p, a, b, 4, HERBES) for a in range(-1, w+1) for b in range(-1, d+1)): continue
        fait += 1; USED[p.rect(-1, -1, w, d)] = True
        if k == "potager": champ(p, 1, 1, w-2, d-2, tv(["citrouille", "choux", "tomates", "carrots"])); p.set(3, 1, 2, ob("epouvantail")); p.set(0, 1, d-1, "spruce_fence") if p.get(0, 1, d-1) <= 1 else None
        elif k == "poules": [p.set(a, 1, b, "spruce_fence") for a in range(w) for b in range(d) if (a in (0, w-1) or b in (0, d-1)) and (a, b) != (2, 0)]; p.set(2, 1, 0, "spruce_fence_gate[facing=north]"); p.set(1, 1, 2, ob("poulailler")); p.set(4, 1, 2, ob("botte_foin")); bete("poule", x+3, y+1, z+1, 3); bete("poule", x+2, y+1, z+1, 3)
        elif k == "linge": [p.box(a, 1, 1, a, 2, 1, "o:poteau_fin[facing=north]") for a in (0, w-1)]; [p.set(a, 2, 1, ob("linge_automne")) for a in range(1, w-1)]; p.set(2, 1, 2, ob("panier_linge")); p.set(4, 1, 0, ob("tabouret_fort"))
        elif k == "ruches": [p.set(a, 1, 1, ob("ruche_paille")) for a in (0, 2, 4)]; [p.set(a, 1, 1, "o:fleurs_braise") for a in (1, 3)]; p.set(4, 1, 0, ob("seau"))
        elif k == "feu": p.set(2, 1, 2, "campfire[facing=north,lit=true]"); [p.set(a, 1, b, ob("tronc_banc", f)) for a, b, f in ((2, 0, S_), (2, 4, N_), (0, 2, E_), (4, 2, O_))]; p.set(4, 1, 0, ob("luth_pose", O_)); p.set(0, 1, 4, ob("tas_bois"))
        elif k == "foin": [p.set(a, h, b, ob("botte_foin" if (a+b) % 2 else "bottes_foin" if h == 1 and a == 0 else "botte_foin", tv((N_, E_)))) for a, b, h in ((0, 1, 1), (1, 1, 1), (2, 1, 1), (1, 2, 1), (2, 2, 1), (1, 1, 2), (2, 2, 2))]; p.set(4, 1, 1, ob("brouette_foin", E_))
        elif k == "enclos":
            [p.set(a, 1, b, "spruce_fence") for a in range(w) for b in range(d) if (a in (0, w-1) or b in (0, d-1)) and (a, b) != (3, 0)]; p.set(3, 1, 0, "spruce_fence_gate[facing=north]"); p.set(1, 1, d-2, ob("abreuvoir")); p.set(w-2, 1, d-2, ob("botte_foin")); p.set(w-3, 1, d-2, ob("botte_foin", E_)); e_ = ("mouton", "vache", "cochon", "chevre")[fait % 4 if n > 1 else int(RV.integers(0, 4))]; [bete(e_, x+a, y+1, z+b, 2) for a, b in ((2, 2), (5, 2), (3, 4))]
        else: tablee(p, 1, 1, 2); p.set(4, 1, 1, ob("rotissoire", O_)); p.set(0, 1, 3, ob("tonneau_couche"))
    return fait
def remplir(y, x0, z0, x1, z1, L, n, marge=2):
    """Les grands vides d'une place ou d'un quai : une cargaison, un etal, un arbre, une tablee... partout ou l'on passe encore autour."""
    T_ = {"cargaison": (3, 3), "arbre": (3, 5), "etal": (7, 4), "tablee": (4, 3), "charrette": (4, 2), "filets": (6, 3), "ancre": (3, 3)}; fait = 0; q = [(x, z) for x in range(x0, x1+1) for z in range(z0, z1+1)]
    for i in RV.permutation(len(q)):
        if fait >= n: break
        x, z = q[i]; k = L[fait % len(L)]; w, d = T_[k]; p = P(x, y, z)
        if not all(vide(p, a, b, 4) for a in range(-marge, w+marge) for b in range(-marge, d+marge)): continue
        fait += 1
        if k == "cargaison": cargaison(p, 0, 0, 3, 3, 3)
        elif k == "arbre": bac(p, 1, 2, "petit", int(RV.integers(0, 4)))
        elif k == "etal": boutique(P(x+3, y, z+1 if hv() else z+2, 0) if 0 else P(x+3, y, z+1, 0), tv([("poissons", "poissons", "poissons"), ("epices", "tissus", "epices"), ("fromages", "viandes", "fromages"), ("babioles", "armes", "chapeaux")]))
        elif k == "tablee": tablee(p, 0, 1, 2); tablee(p, 2, 1, 2) if 0 else p.set(3, 1, 1, ob("tonneau_couche", O_)); p.set(3, 2, 1, ob("chopes_biere"))
        elif k == "charrette": charette(p, 1, 1, tv(["tonneaux", "marchandises", "foin"]), O_)
        elif k == "filets": [p.box(a, 1, 1, a, 3, 1, "o:poteau_fin[facing=north]") for a in (0, 5)]; [p.set(a, h, 1, ob("filet_corde")) for a in range(1, 5) for h in (2, 3)]; place(p, [(2, 0, "tas_filet", N_), (4, 2, "casiers_homard", S_), (1, 2, "tabouret_fort", N_)])
        else: [p.set(a, 1, b, PF if a == b == 1 else dal(PF)) for a in range(3) for b in range(3)]; p.set(1, 2, 1, ob("ancre_fer"))
    return fait
# ------------------------------------------------------------------ la place du marche
def marche():
    p = P(0, YF, 0)
    for x, z, r, L in ((-6, 53, 2, ("tissus", "chapeaux", "tissus")), (6, 53, 2, ("poteries", "epices", "babioles"))): boutique(P(x, YF, z, r), L)
    for (a, b, r), L in zip(((-17, 50, 0), (13, 50, 0), (-17, 74, 2), (13, 74, 2), (-19, 62, 1), (19, 62, 3)), (("fleurs", "fleurs", "epices"), ("fromages", "viandes", "fromages"), ("poissons", "poissons", "viandes"), ("jouets", "babioles", "jouets"), ("armes", "armes", "babioles"), ("epices", "fromages", "poteries"))): q = P(a+(2 if r in (0, 2) else 0), YF, b, r); [q.set(c, 1, 0, ob("etalage_"+n)) for c, n in zip((-1, 0, 1), L)]
    # la fontaine a deux vasques, la roue du port dressee dessus, des bancs autour
    f = 77; bassin(p, 0, f, 4)
    for i in range(-2, 3):
        for k in range(-2, 3): d = (i*i+k*k)**.5; 0 < d < 2.5 and p.set(i, 3, f+k, dal(PF, True) if d > 1.2 else PF); d < 2.5 and p.set(i, 4, f+k, "air") ; d < 1.5 and d > 0 and p.set(i, 4, f+k, "water"); 1.5 <= d < 2.5 and p.set(i, 4, f+k, dal(PF))
    p.box(0, 1, f, 0, 5, f, PF); p.set(0, 6, f, ob("grande_roue", "south")); p.box(-1, 5, f, 1, 5, f, "air"); p.set(0, 5, f, PF); [p.set(i, 5, f+k, esc(PF, g)) for i, k, g in ((1, 0, O_), (-1, 0, E_))] if 0 else None; p.set(0, 6, f+1, "air")
    for s in (-1, 1): [p.set(s*7, 1, f+k, ob("banc_rue", O_ if s < 0 else E_)) if 0 else p.set(s*7, 1, f+k, ob("banc_rue", E_ if s < 0 else O_)) for k in (-1, 0)]; p.set(s*7, 1, f-2, ob("tonneau_automne")); p.set(s*7, 1, f+1, ob("tonneau_automne")); [p.set(s*6, 1, b, ob("banc_rue", E_ if s < 0 else O_)) for b in (61, 62)]; p.set(s*6, 1, 60, ob("jardiniere_automne", E_ if s < 0 else O_))
    # les musiciens : une petite estrade sous la toile, au sud-ouest
    q = P(-18, YF, 82, 1 if 0 else 2); USED[q.rect(-4, -3, 4, 3)] = True; q.box(-3, 1, -2, 3, 1, 2, PM); q.murs(-3, 1, -2, 3, 1, 2, PS); [q.box(a, 2, b, a, 5, b, po()) for a in (-3, 3) for b in (-2, 2)]; [q.set(a, 6, b, dal(RU if a % 2 else EC)) for a in range(-4, 5) for b in range(-3, 4)]; [q.set(a, 6, b, (RU if a % 2 else EC)) for a in range(-3, 4) for b in range(-1, 2)]; [q.set(a, 1, 3, esc(PM, N_)) for a in (-1, 0, 1)]
    [q.set(a, 2, b, ob(n, f_)) for a, b, n, f_ in ((-2, -1, "tambour", S_), (0, -1, "luth_pose", S_), (2, -1, "tabouret_rouge", S_), (1, 0, "tabouret_rouge", S_), (-1, 0, "tambour", S_))]; [q.set(a, 5, 2, ob("fanions_automne")) for a in range(-2, 3)]; q.set(0, 5, 0, LAP) if 0 else None; [q.set(s*3, 4, 3, LAM+"[facing=south]") for s in (-1, 1)]; habite("a_musicien", -18, YF+2, 82, 2)
    # le coin des grillades, au sud-est : la broche, les tonneaux en perce, les tablees
    q = P(17, YF, 81); [q.set(a, 1, b, ob(n, f_)) for a, b, n, f_ in ((-5, 0, "rotissoire", S_), (-4, -2, "comptoir_fort", S_), (-5, -2, "tonneau_couche", S_), (-6, -2, "tonneau_couche", S_), (-3, -2, "comptoir_fort", S_), (-2, -2, "etalage_viandes", S_), (-6, 0, "tas_bois", S_))]; [q.set(a, 2, -2, ob(n)) for a, n in ((-4, "chopes_biere"), (-3, "repas"), (-5, "tonneau_couche"))]; [tablee(q, a, b, 2) for a, b in ((0, 1), (4, 1), (1, -2), (5, -2))]; habite("a_tavernier", 13, YF+1, 80, 4); habite("a_marin", 18, YF+1, 83, 6)
    # le castelet et ses bancs ; les marchands assis par terre ; les charrettes
    q = P(-9, YF, 69); [vide(q, a, 0) for a in (-1, 0, 1)]; q.set(0, 1, 0, ob("castelet")); [q.set(s, 1, 0, "barrier") for s in (-1, 1)]; [q.set(a, 1, b, ob("tronc_banc", S_)) for b in (-3, -5) for a in (-1, 0, 1)]; habite("a_fermiere", -9, YF+1, 65, 5)
    for s, b in ((1, 65), (-1, 57)):
        for i in (0, 1):
            for k in (0, 1): p.set(s*11+i, 1, b+k, ob("tapis_bric", tv(NSEW)))
        p.set(s*11+(3 if s > 0 else -2), 1, b, ob("portant_tapis", E_ if s < 0 else O_)); habite("a_marchande" if s > 0 else "a_grandmere", s*11, YF+1, b+2, 4)
    [charette(p, a, b, n, f_) for a, b, n, f_ in ((23, 56, "foin", S_), (-23, 69, "courges", N_), (9, 84, "fleurs", O_), (-8, 84, "marchandises", E_), (23, 70, "tonneaux", N_))]
    for a, b, g, c in ((-22, 46, "petit", 1), (22, 46, "petit", 3), (10, 59, "petit", 0), (-10, 62, "petit", 2)): bac(p, a, b, g, c)
    place(p, [(4, 69, "baquet_pommes", N_), (5, 69, "tonneau_fort", N_), (3, 69, "cageot_pommes", N_), (-3, 57, "panneau_avis", N_), (3, 57, "ardoise_menu", S_), (25, 62, "table_damier", N_), (25, 61, "tabouret_fort", N_), (25, 63, "tabouret_fort", N_), (-25, 61, "table_cartes_jeu", N_), (-25, 60, "tabouret_rouge", N_), (-25, 62, "tabouret_rouge", N_), (-22, 53, "pompe_rue", E_), (-22, 54, "tonneau_pluie", E_), (21, 53, "chevalet", O_), (22, 53, "tabouret_fort", N_), (-4, 48, "cage_poules", S_), (-3, 48, "botte_foin", S_), (4, 48, "sacs_farine", S_)])
    # le carreau des maraichers, devant la halle : des rangs de cageots a meme le sol ; au sud, deux arbres et des massifs au croisement des rues
    for a0, b in ((-20, 44), (-9, 44), (6, 44), (17, 44)):
        for i in range(4): vide(p, a0+i, b) and p.set(a0+i, 1, b, ob(tv(["cageot_pommes", "cageot_courges", "cageot_legumes", "cageot_raisin", "cageot_pains"]), S_)); hv(.5) and p.libre(a0+i, 1, b-1, ob(tv(["caisse_fort", "sacs_farine", "cageot_courges", "tonneau_fort"]))) if vide(p, a0+i, b-1) else None
        hv(.7) and PAL[p.get(a0+1, 1, b-1)].startswith("o:caisse") and p.set(a0+1, 2, b-1, ob("cageot_pommes")); habite(tv(["a_fermiere", "a_marchande", "a_bucheron"]), a0+2, YF+1, b+2, 4)
    for i in range(-2, 3):   # le massif rond, au milieu du croisement
        for k in range(-2, 3):
            d = (i*i+k*k)**.5
            if d < 2.6: p.set(i, 1, 88+k, PF if d > 1.5 else "o:herbe_feuilles"); d <= 1.5 and (i or k) and p.set(i, 2, 88+k, "o:"+tv(["fleurs_braise", "touffe_or", "fleurs_corail", "fleurs_neige"]))
    p.set(0, 1, 88, PF); p.set(0, 2, 88, ob("poteau_route"))
    for z in range(94, 122, 7): [vide(p, s*3, z, 7) and not porte_pres(P(s*3, YF, z, 1 if s < 0 else 3), 0, 0, 1, 3) and oriflamme(p, s*3, z, 4, "rouge" if (z//7+s) % 2 else "ecrue", E_ if 0 else N_) for s in (-1, 1)]   # l'allee d'honneur
    for s in (-1, 1): bac(p, s*15, 88, "petit", 1 if s < 0 else 0); place(p, [(s*19, 88, "bouquet" if 0 else "tonneau_automne", N_), (s*20, 88, "etalage_fleurs", N_ if s > 0 else S_), (s*21, 88, "etalage_fleurs", N_ if s > 0 else S_), (s*22, 88, "tonneau_automne", N_)])
    [oriflamme(p, a, b, 4, c, f_) for a, b, c, f_ in ((-10, 41, "rouge", S_), (10, 41, "rouge", N_), (-27 if 0 else -11, 86, "ecrue", N_), (11, 86, "ecrue", S_)) if vide(p, a, b)]
    for w, x, z, r in (("a_marchande", -15, 55, 5), ("a_boulangere", 15, 55, 5), ("a_pecheur", -15, 69, 4), ("a_marchand" if 0 else "a_marin", 3, 72, 16), ("a_garde", -4, 42, 4), ("a_garde", 4, 42, 4), ("a_bucheron", -3, 56, 14), ("a_serveuse", 24, 66, 8), ("a_cartographe", 8, 47, 12), ("a_forgeron", -17, 64, 4), ("a_grandmere", -6, 64, 9), ("a_fermiere", 15, 69, 5), ("a_capitaine", 0, 88, 20), ("a_mineur", 9, 72, 15)): habite(w, x, YF+1, z, r)
    [bete(*q) for q in (("chat", 12, YF+1, 47, 8), ("chat", -20, YF+1, 77, 8), ("chien", -5, YF+1, 66, 10), ("poule", -2, YF+1, 49, 5), ("poule", 1, YF+1, 46, 5), ("chien", 20, YF+1, 80, 6))]
# ------------------------------------------------------------------ les quais
def quais():
    y = 65; p = P(0, y, 0); dispo = lambda a0, b0, a1, b1: all(vide(p, a, b, 4) for a in range(a0, a1+1) for b in range(b0, b1+1))
    # la criee : une halle ouverte ou l'on vend la peche
    for c in (25, 26, 27, 28, 24):
        if dispo(c, 384, c+14, 394): break
    else: print("  la criee n'a pas sa place"); c = None
    if c is not None:
        q = P(c, y, 384); USED[q.rect(-1, -1, 15, 11)] = True; q.box(0, 0, 0, 14, 0, 10, DF)
        for a in (0, 5, 9, 14):
            for b in (0, 10): q.box(a, 1, b, a, 5, b, po()); q.set(a, 1, b, PF)
        q.murs(0, 5, 0, 14, 5, 10, po("x")); [q.set(a, 5, b, po("z")) for a in (0, 14) for b in range(1, 10)]; [q.box(a, 5, 1, a, 5, 9, po("z")) for a in (5, 9)]; toit(q, 0, 0, 14, 10, 6, "x", mur=PS, poinçon=False); [q.set(a, 4, b, LAP) for a in (5, 9) for b in (5,)]; [q.set(a, 4, b, ob("console_bois", f)) for a in () for b, f in ()]
        for b, f in ((3, N_), (7, S_)): [q.set(a, 1, b, ob("etalage_"+n, f)) for a, n in ((2, "poissons"), (3, "poissons"), (4, "poissons"), (6, "poissons"), (7, "viandes" if 0 else "poissons"), (8, "poissons"), (10, "poissons"), (11, "poissons"), (12, "poissons")) if a not in (5, 9)]
        [q.set(a, 1, 5, ob(n)) for a, n in ((3, "cageot_poissons"), (4, "tonneau_fort"), (10, "cageot_poissons"), (11, "caisse_fort"), (7, "table_fort"))]; q.set(7, 2, 5, ob("balance_or")); [q.set(a, 1, b, ob("thon_pendu", f)) for a, b, f in ((1, 5, E_), (13, 5, O_))]; q.set(-1, 1, 11, ob("ardoise_menu", S_)) ; habite("a_pecheur", c+3, y+1, 389, 4); habite("a_marchande", c+10, y+1, 389, 5); bete("chat", c+6, y+1, 396, 6); bete("chat", c+12, y+1, 396, 6)
    # le bateau en reparation, sur ses cales
    for c in (-48, -52, -44, -40, -56):
        if dispo(c-6, 402, c+6, 408):
            E = P(c, y+2, 405); bateau(E, 0, 0, 11, False, 0, "x", False); [p.set(c+i, 1, 405+k, po("z", "miel")) for i in (-3, 3) for k in (-1, 0, 1)]; [p.set(c+i, 1, 405+k, ob("poutre_sombre" if 0 else "rondins", E_)) for i in (-1, 1) for k in (0,)]; place(p, [(c-5, 402, "treteau_scie", S_), (c-2, 408, "planches_pile", N_), (c-1, 408, "planches_pile", N_), (c+2, 408, "etabli_fort", S_), (c+4, 408, "tonneau_fort", N_), (c, 402, "echelle_mur", N_), (c+4, 402, "voile_pliee", N_)]); USED[p.rect(c-6, 402, c+6, 408)] = True; habite("a_bucheron", c+1, y+1, 409, 5); break
    # les filets tendus, la cloche, le cabestan, la grue
    for c in (-32, -30, -28, -34):
        if dispo(c, 406, c+8, 406): [p.box(a, 1, 406, a, 4, 406, "o:poteau_fin[facing=north]") for a in (c, c+4, c+8)]; [p.set(a, h, 406, ob("filet_corde")) for a in range(c+1, c+8) for h in (2, 3) if a != c+4]; place(p, [(c+2, 408, "tas_filet", N_), (c+3, 408, "tabouret_fort", N_), (c+6, 407, "casiers_homard", S_)]); habite("a_pecheur", c+4, y+1, 409, 4); break
    for c in (44, 46, 42, 20):
        if dispo(c-7, 407, c+1, 410): grue(p, c, 409, 1, 6, "w", h=8); p.murs(c-1, 1, 408, c+1, 1, 410, PF); cargaison(p, c-7, 406, 3, 2, 2); break
    place(p, [(-1, 410, "cloche_quai", S_), (-12, 410, "cabestan", N_), (24, 410, "cabestan", N_), (4, 410, "maquette_bateau" if 0 else "poteau_route", N_)]); habite("a_marin", -1, y+1, 407, 9); habite("a_capitaine", 20, y+1, 407, 16)
    for a, b, w, d, h in ((-22, 403, 3, 3, 3), (-8, 405, 3, 2, 2), (18, 405, 3, 3, 3), (37, 402, 3, 3, 3), (70, 403, 3, 3, 3), (-66, 404, 3, 3, 2), (52, 407, 4, 2, 2)): dispo(a-1, b-1, a+w, b+d) and cargaison(p, a, b, w, d, h)
    for a, b, r, L in ((-14, 406, 0, ("poissons", "poissons", "poissons")), (26, 406, 0, ("epices", "tissus", "babioles")), (62, 406, 0, ("poissons", "fromages", "poissons")), (-36, 404, 0, ("armes", "babioles", "chapeaux"))):
        if dispo(a-4, b-1, a+4, b+3): boutique(P(a, y, b, r), L, ("caisse_fort", "tonneau_fort", "cageot_poissons")); habite(tv(["a_marchande", "a_pecheur", "a_fermiere"]), a, y+1, b-3, 4)
    n = 0
    for a in range(-62, 78, 13):   # des arbres dans leur bac, des bancs devant la mer
        if dispo(a-2, 403, a+2, 408): bac(p, a, 405, "petit", int(RV.integers(0, 4))); n += 1
    for a in range(-64, 79, 9): vide(p, a, 411) and vide(p, a+1, 411) and all(p.get(a+i, 1, 413) > 1 or 1 for i in (0,)) and place(p, [(a, 410, "banc_rue", S_), (a+1, 410, "banc_rue", S_)])
    for a in range(-66, 80, 12):   # les mats, leurs toiles, et les fanions de l'un a l'autre
        if vide(p, a, 412): oriflamme(p, a, 412, 5, "rouge" if (a//12) % 2 else "ecrue", S_)
    for a in range(-66, 68, 12): PAL[p.get(a, 5, 412)].startswith("o:poteau") and PAL[p.get(a+12, 5, 412)].startswith("o:poteau") and garlande(p, a+1, a+11, 5, 412)
    place(p, [(-67, 410, "canon", N_), (-65, 410, "boulets", N_), (78, 410, "canon", N_), (76, 410, "boulets", N_)]); g_ = remplir(y, -64, 385, 74, 408, ["arbre", "cargaison", "etal", "tablee", "filets", "arbre", "charrette", "cargaison", "etal", "ancre"], 18); m = rue(y, -66, 403, 78, 411, "x", (2, 6), PORTS*3+SCENES, (0, 1), 1)+rue(y, -66, 383, 78, 390, "x", (1, 4), PORTS+SCENES); print("quais :", n, "arbres", g_, "ensembles", m, "scenes", contre_murs(y, -68, 381, 80, 402, .3), "contre les murs")
    for w, x, z, r in (("a_marin", -40, 411, 8), ("a_marin", 34, 411, 8), ("a_serveuse", 10, 403, 7), ("a_tavernier", 5, 402, 4), ("a_garde", -4, 386, 5), ("a_cartographe", 48, 404, 12), ("a_grandmere", -50, 402 if 0 else 401, 8), ("a_musicien", 14, 403, 5)): habite(w, x, y+1, z, r)
    [bete(*q) for q in (("chat", -20, y+1, 410, 9), ("chat", 60, y+1, 410, 9), ("chien", 6, y+1, 405, 9), ("poule", -30, y+1, 387, 6), ("poule", -28, y+1, 388, 6))]; E2 = P(0, 62, 0)
# ------------------------------------------------------------------ les rues, puis les hameaux
def rues():
    n = [rue(YF, *q) for q in ((-94, 85, -30, 91), (28, 85, 94, 91), (-98, 34, -30, 39), (28, 34, 98, 39), (-60, -14, 72, -9))]; n += [rue(YF, *q, "z", (0, 2)) for q in ((-4, 94, 4, 124), (-6, -6, 6, 24), (-56, -6, -51, 30), (52, -6, 57, 30), (-56, 44, -51, 82), (52, 44, 57, 82))]; m = contre_murs(YF, -100, -16, 100, 126, .17)
    f = [au_dessus(YF, x0, x1, z0, z1, ax) for x0, x1, z0, z1, ax in ((-94, -30, 85, 91, "x"), (30, 94, 85, 91, "x"), (-98, -30, 34, 39, "x"), (30, 98, 34, 39, "x"), (-4, 4, 92, 124, "z"), (-56, -51, -6, 82, "z"), (52, 57, -6, 82, "z"), (-6, 6, -6, 24, "z"))]; j = jardins(YF, -100, -16, 100, 126, 26)
    p = P(0, YF, 0); k = 0
    for x in range(-88, 90, 22):
        for z, g in ((86, N_), (90, S_)): vide(p, x, z, 6, PAVES) and vide(p, x+1, z, 6) and k % 2 == (z > 88) and oriflamme(p, x, z, 4, "rouge" if k % 4 < 2 else "ecrue", N_); k += z > 88
    place(p, [(-26, 88, "poteau_route", N_), (26, 88, "poteau_route", N_), (0, 30, "poteau_route", N_), (-50, 38, "poteau_route", N_), (51, 38, "poteau_route", N_)]); print("rues :", n, "scenes ;", m, "contre les murs ;", f, "fils tendus ;", j, "jardins")
    for w, x, z, r in (("a_boulangere", -6, 99, 6), ("a_garde", -3, 122, 3), ("a_garde", 3, 122, 3), ("a_forgeron", 40, 94, 5), ("a_marin", -60, 88, 18), ("a_grandmere", -78, 88, 9), ("a_fermiere", 66, 88, 14), ("a_bucheron", 84, 88, 12), ("a_serveuse", -36, 94, 8), ("a_marchande", -70, 37, 12), ("a_mineur", -88, 37, 14), ("a_cartographe", 42, 36, 7), ("a_boulangere", 72, 37, 12), ("a_marin", 90, 37, 12), ("a_grandmere", -40, 36, 7), ("a_tavernier", 30, 62, 4), ("a_musicien", -60, -3, 8), ("a_fermiere", 24, -12, 12), ("a_marchande", -30, -12, 12), ("a_pecheur", 0, 14, 12), ("a_bucheron", 54, 60, 9), ("a_capitaine", -54, 60, 14)): habite(w, x, YF+1, z, r)
    [bete(*q) for q in (("chat", -66, YF+1, 88, 9), ("chat", 72, YF+1, 88, 9), ("chien", -40, YF+1, 88, 12), ("chien", 60, YF+1, 37, 12), ("chat", 2, YF+1, 104, 9), ("chat", -74, YF+1, 0, 9), ("poule", 30, YF+1, 37, 6), ("poule", 32, YF+1, 38, 6), ("chat", 54, YF+1, 20, 9))]
def hameaux():
    y = PADS["bourg"][4]; n = [rue(y, -60, 258, 4, 266, sol=TOUT), rue(y, -31, 237, -25, 287, "z", sol=TOUT)]; c = contre_murs(y, -64, 234, 10, 290, .3); au_dessus(y, -60, 4, 258, 266, "x", 9); g = jardins(y, -64, 234, 10, 290, 5)
    for w, x, z, r in (("a_tavernier", -14, 262, 6), ("a_fermiere", -40, 262, 10), ("a_marchande", -18, 262, 12), ("a_marin", -28, 250, 14), ("a_grandmere", -50, 262, 7), ("a_musicien", -22, 268 if 0 else 264, 5)): habite(w, x, y+1, z, r)
    [bete(*q) for q in (("chien", -34, y+1, 262, 10), ("chat", -6, y+1, 262, 8), ("poule", -48, y+1, 263, 5), ("poule", -46, y+1, 263, 5))]
    y = PADS["bucherons"][4]; n.append(rue(y, -352, 235, -308, 241, sol=TOUT)); n.append(rue(y, -332, 219, -328, 257, "z", (2, 5), sol=TOUT)); contre_murs(y, -354, 216, -306, 260, .3); g += jardins(y, -356, 214, -304, 262, 3, ["feu", "foin", "potager"]); [habite(w, x, y+1, z, r) for w, x, z, r in (("a_bucheron", -340, 238, 10), ("a_bucheron", -322, 238, 8), ("a_fermiere", -330, 246, 9))]; bete("chien", -334, y+1, 240, 9)
    y = PADS["hameau"][4]; n.append(rue(y, 74, -190, 110, -186, sol=TOUT)); contre_murs(y, 70, -194, 114, -158, .3); g += jardins(y, 66, -196, 118, -156, 3, ["ruches", "poules", "linge"]); [habite(w, x, y+1, z, r) for w, x, z, r in (("a_fermiere", 90, -186, 8), ("a_grandmere", 100, -184, 7), ("a_bucheron", 82, -186, 8))]; bete("chat", 94, y+1, -188, 7)
    y = PADS["pecheurs"][4]; n.append(rue(y, 184, 399, 238, 408, "x", (2, 5), PORTS*2+SCENES[:6], sol=TOUT)); y2 = PADS["pecheurs_haut"][4]; n.append(rue(y2, 186, 374, 242, 379, "x", (2, 5), SCENES, (1, 1), 1)); [contre_murs(a, 182, b, 244, c_, .3) for a, b, c_ in ((y, 384, 400), (y2, 360, 378))]; [habite(w, x, v+1, z, r) for w, x, v, z, r in (("a_pecheur", 200, y, 404, 7), ("a_pecheur", 226, y, 404, 7), ("a_marchande", 212, y, 402, 8), ("a_grandmere", 206, y2, 377, 7), ("a_marin", 230, y2, 377, 8))]; bete("chat", 214, y+1, 405, 8); bete("chat", 196, y+1, 406, 8)
    for n_, k_, L_ in (("ferme", 4, ["enclos", "enclos", "foin", "enclos"]), ("ecuries", 3, ["enclos", "foin", "enclos"]), ("vigne", 2, ["table", "enclos"]), ("moulin", 2, ["foin", "enclos"]), ("bourg", 1, ["enclos"]), ("hameau", 1, ["enclos"]), ("bucherons", 1, ["enclos"])): a0, b0, a1, b1, y = PADS[n_]; g += jardins(y, a0-4, b0-4, a1+4, b1+4, k_, L_)
    for w, n_, r in (("a_fermiere", "ferme", 9), ("a_bucheron", "scierie", 8), ("a_fermiere", "vigne", 8), ("a_tavernier", "auberge", 6), ("a_garde", "pont est", 4), ("a_garde", "pont ouest", 4), ("a_mineur", "mine", 7), ("a_marin", "chantier", 10), ("a_bucheron", "chantier", 8), ("a_boulangere", "moulin", 6), ("a_capitaine", "capitaine", 6), ("a_bucheron", "chasse", 6), ("a_marin", "phare", 6), ("a_cartographe", "camp", 6), ("a_fermiere", "ecuries", 7)): x, z = bati_.ENTREES[n_]; habite(w, x, int(H[I(x, z)])+1, z, r)
    print("hameaux :", n, "scenes ;", g, "jardins")
# ------------------------------------------------------------------ la grande salle du donjon : les cotes
def grande_salle():
    D = P(0, YD, DONJON[3], 2).sub(0, 0, 14); s_ = lambda L: place(D, [(a, b, n, f, 2+(y[0] if y else 0)) for a, b, n, f, *y in L]); y = 2
    for s in (-1, 1):   # on vide d'abord les cotes de ce qui y trainait, sauf l'escalier
        for a in (7, 8, 9, 11, 12):
            for b in range(1, 21):
                if s > 0 and a > 10 and b > 14: continue
                for h in (2, 3): n = PAL[D.get(s*a, h, b)]; n.startswith("o:") and not any(k in n for k in ("poutre", "planches", "lanterne", "fenetre", "volet", "lattes", "bibli", "livres")) and D.set(s*a, h, b, "air")
    # a gauche en entrant : la salle d'armes, le banquet, le coin des livres
    L_ = -1
    s_([(L_*12, 2, "armure", E_), (L_*12, 3, "armoire_armes", E_), (L_*12, 4, "armoire_armes", E_), (L_*12, 5, "armure", E_), (L_*12, 6, "tonneau_epees", E_), (L_*12, 7, "ratelier_lances", E_), (L_*9, 3, "table_chemin", N_), (L_*9, 4, "table_chemin", N_), (L_*9, 3, "maquette_bateau", N_, 1), (L_*9, 4, "bougies", N_, 1), (L_*8, 6, "canon", N_)])
    s_([(L_*12, 9, "tonneau_couche", E_), (L_*12, 10, "desserte", E_), (L_*12, 11, "desserte", E_), (L_*12, 12, "desserte", E_), (L_*12, 13, "tonneau_couche", E_), (L_*12, 9, "tonneau_couche", E_, 1), (L_*12, 13, "tonneau_couche", E_, 1), (L_*9, 10, "table_chemin", E_), (L_*9, 11, "table_chemin", E_), (L_*9, 12, "table_chemin", E_), (L_*9, 10, "repas", E_, 1), (L_*9, 11, "chopes_biere", E_, 1), (L_*9, 12, "repas", E_, 1), (L_*9, 9, "banc_fort" if 0 else "tabouret_rouge", N_), (L_*9, 13, "tabouret_rouge", N_), (L_*8, 10, "banc_fort", E_), (L_*8, 11, "banc_fort", E_), (L_*8, 12, "banc_fort", E_)])
    s_([(L_*12, 16, "etagere_livres_fort", E_), (L_*12, 17, "etagere_livres_fort", E_), (L_*12, 18, "etagere_haute", E_), (L_*12, 19, "etagere_livres_fort", E_), (L_*12, 20, "coffre_tresor", E_), (L_*12, 16, "etagere_livres_fort", E_, 1), (L_*12, 17, "etagere_livres_fort", E_, 1), (L_*12, 19, "etagere_livres_fort", E_, 1), (L_*11, 20, "tas_livres", N_), (L_*9, 17, "bureau_fort", N_), (L_*9, 18, "chaise_fort", N_), (L_*9, 17, "livre_carte", N_, 1), (L_*8, 17, "globe_fort", N_), (L_*8, 19, "chevalet", E_)])
    # a droite : les trophees et le tresor, les jeux
    s_([(12, 2, "armure", O_), (12, 3, "coffre_tresor", O_), (12, 4, "caisse_lingots", O_), (12, 5, "coffre_tresor", O_), (12, 6, "tas_or", O_), (12, 7, "armure", O_), (9, 3, "table_chemin", N_), (9, 4, "table_chemin", N_), (9, 3, "globe_fort", N_, 1), (9, 4, "livre_carte", N_, 1), (8, 6, "canon", N_)])
    s_([(12, 9, "tonneau_fort", O_), (12, 10, "banc_rue", O_), (12, 11, "banc_rue", O_), (12, 12, "desserte", O_), (12, 13, "tonneau_couche", O_), (9, 10, "table_cartes_jeu", N_), (9, 9, "tabouret_rouge", N_), (9, 11, "tabouret_rouge", N_), (9, 13, "table_damier", N_), (9, 12, "tabouret_rouge", N_), (9, 14, "tabouret_rouge", N_), (8, 17, "luth_pose", N_), (8, 18, "tambour", N_), (8, 19, "tabouret_rouge", N_)])
    for s in (-1, 1):   # aux poteaux : des toiles et des armes croisees ; des candelabres ; des tapis ; aux murs, la tapisserie et les trophees
        f, g = (O_, E_) if s > 0 else (E_, O_)
        for b in (8, 15): D.libre(s*9, y+2, b, ob("trophee_armes", f)) if D.get(s*9, y+2, b) <= 1 else D.set(s*9, y+2, b, LAM+f"[facing={f}]")
        [D.libre(s*9, y, b, ob("candelabre_fort")) for b in (1, 8, 15, 20)]; D.set(s*12, y+2, 4 if s < 0 else 4, ob("trophee_armes", f)) if D.get(s*12, y+2, 4) <= 1 else None; D.libre(s*12, y+1, 11, ob("tapisserie_cerf", f)) if 0 else None
        for b in range(2, 7):
            for a in (10 if 0 else 11,): D.libre(s*a, y, b, "o:tapis_fort_11[facing=north]") if 0 else None
    for s in (-1, 1):   # de grandes bannieres pendent de la mezzanine
        for b, n, h_ in ((4, "ban_cerf", 3), (11, "ban_roue", 4), (18, "ban_cerf", 3)): all(D.get(s*9, 7-j, b+i) <= 1 for i in (0, 1) for j in range(h_)) and drap(D, s*9, 8-h_, b, O_ if s > 0 else E_, n, 2, h_)
    # l'allee de la porte a la grande table : le tapis, les bannieres, deux feux
    [D.libre(s*3, y, b, ob(n)) for s in (-1, 1) for b, n in ((2, "candelabre_fort"), (5, "candelabre_fort"))]; [D.libre(s*5, y, b, ob("banc_rue", E_ if s < 0 else O_)) for s in (-1, 1) for b in (3, 4)]; [D.libre(s*6, y, 1, ob("tonneau_automne")) for s in (-1, 1)]; q = Piece(D, -9, 1, 9, 21, 1, 10, []); hasattr(q, "tapis") and q.tapis(-1, 1, 1, 5)
    Q = lambda a, b: D.at(a, b); [habite(w, Q(a, b)[0], YD+2, Q(a, b)[1], r) for w, a, b, r in (("a_garde", -4, 1, 2), ("a_garde", 4, 1, 2), ("a_capitaine", 0, 16, 5), ("a_serveuse", -10 if 0 else -7, 14, 5), ("a_cartographe", 6, 16, 5))]; [habite(w, x, YD+1, z, r) for w, x, z, r in (("a_garde", -8, DONJON[3]-3, 4), ("a_garde", 8, DONJON[3]-3, 4))]
def tout(bati):
    global bati_
    bati_ = bati; e1, e2 = RK.bit_generator.state, None; marche(); quais(); rues(); hameaux(); grande_salle(); RK.bit_generator.state = e1; print("vie : postes", len(POSTES), "betes", len(BETES))
# ------------------------------------------------------------------ les derniers venus : toujours a la suite, pour que les mondes deja crees gardent les leurs
VENUS = []
def venus():
    """Les dix metiers des deux planches qui manquaient : au bourg, sur les quais, au chantier, au chateau, dans les hameaux et aux bois."""
    def ici(w, x, z, r, y=None): VENUS.append((w, x, int(H[I(x, z)])+1 if y is None else y, z, r))
    for w, L in {"a_paysan": ((-14, 74, 7), (22, 52, 6), (66, 92, 10), (40, -12, 9), (-44, 258, 9), (-334, 232, 8)), "a_couturiere": ((13, 59, 5), (-36, 38, 8), (44, 62, 7), (-34, 262, 7)), "a_epices": ((-12, 66, 5), (60, 38, 8), (22, 405, 6), (-74, 90, 8)), "a_ancien": ((-3, 78, 9), (-46, 252, 7), (-62, 62, 8)),
                 "a_messager": ((5, 62, 18), (2, 102, 14), (-12, 406, 14), (-4, -14, 14), (70, 86, 10), (-26, 258, 10)), "a_guerriere": ((-7, 50, 6), (12, 92, 12), (-20, 407, 10), (-10, 118, 5), (84, 36, 9)), "a_charpentier": ((12, 408, 7), (-52, 410, 7), (48, 92, 6)), "a_vieux_marin": ((30, 408, 7), (-34, 408, 6), (16, 84, 5), (218, 404, 6)),
                 "a_archere": ((4, 118, 6), (-90, 60, 9), (-328, 250, 9), (94, -184, 7)), "a_savant": ((-12, 51, 7), (-50, -4, 8), (46, 36, 7))}.items(): [ici(w, *q) for q in L]
    for w, n_, r in (("a_paysan", "ferme", 9), ("a_paysan", "vigne", 8), ("a_paysan", "moulin", 7), ("a_charpentier", "chantier", 9), ("a_charpentier", "scierie", 8), ("a_vieux_marin", "phare", 6), ("a_vieux_marin", "capitaine", 6), ("a_archere", "chasse", 6), ("a_archere", "camp", 6), ("a_guerriere", "pont est", 5), ("a_messager", "auberge", 7), ("a_savant", "camp", 6)): ici(w, *bati_.ENTREES[n_], r)
    [ici(w, x, z, r, 96) for w, x, z, r in (("a_savant", 7, -59, 5), ("a_guerriere", -6, -48, 4))]
# ------------------------------------------------------------------ apres la marche a pied : chaque poste sur une case ou l'on arrive
def ecrire_postes(bits):
    venus(); pris, L = [], []; lit = lambda x, y, z: (lambda k: bits[k >> 3] >> (k & 7) & 1)(((x-X0)*N+z-Z0)*NY+y-Y0); rate = []
    for qui, x, y, z, r in POSTES+[("@"+q, *o) for q, *o in BETES]+VENUS:
        bon = None; e = 1.3 if qui[0] == "@" else 2.6
        for c in range(0, 10):
            for a in range(x-c, x+c+1):
                for b in range(z-c, z+c+1):
                    if max(abs(a-x), abs(b-z)) != c: continue
                    for h in (y-1, y, y-2, y+1):   # h : le dernier bloc sous ses pieds
                        if not lit(a, h, b) or V[a-X0, b-Z0, h+1-Y0] > 1 or V[a-X0, b-Z0, h+2-Y0] > 1 or any(np.hypot(a-u, b-w) < e for u, w in pris): continue
                        ou = sum(1 for i in range(-2, 3) for k in range(-2, 3) if any(lit(a+i, h+j, b+k) for j in (-1, 0, 1))); s = np.hypot(a-x, b-z)-.08*ou
                        if ou >= (6 if qui[0] == "@" else 10) and (bon is None or s < bon[0]): bon = (s, a, h+1, b)
            if bon and c >= 2: break
        if bon is None: rate.append((qui, x, y, z)); continue
        pris.append((bon[1], bon[3])); MOBS.append([bon[1], bon[2], bon[3], {"chat": "cat", "poule": "chicken", "chien": "wolf", "vache": "cow", "cochon": "pig", "mouton": "sheep", "chevre": "goat"}[qui[1:]]]) if qui[0] == "@" else L.append(dict(qui=qui, x=bon[1], y=bon[2], z=bon[3], r=r))
    json.dump(L, open("src/main/resources/onepiece_habitants23.json", "w"), separators=(",", ":")); print("postes de l'ile d'automne :", len(L), "sur", len(POSTES)+len(VENUS), "betes", len(MOBS), rate)
