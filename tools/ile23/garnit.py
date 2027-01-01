"""Ce qu'il reste dans le vieux chateau : le banquet interrompu, la salle d'armes, la bibliotheque, le tresor du roi et sa crypte sous l'estrade, le camp des pillards dans la cour, les maisons eventrees, la tour. Des coffres partout (@chateau, @chateau_roi : world/Town.java).
Ne pose que la ou il n'y a rien, ou des gravats. Passe avant les squelettes (morts.py)."""
import re; import numpy as np
from flore import *
from kit import ob
from batiments import piece
OU = re.compile("o:(gravats|pierre_tombee|planche_cassee|pierre_fort_dalle|pierre_fort_moussue_dalle|feuilles_tombees|touffe_)"); R_ = np.random.default_rng(2361); NB = [0, 0]
def coffre(f="north", roi=False): return f"@chateau{'_roi' if roi else ''}[facing={f}]"
def vide(p, a, y, b): v = p.get(a, y, b); x, z = p.at(a, b); return v == 1 or v == 0 and p.y+y > H[I(x, z)] or v > 1 and bool(OU.match(PAL[v]))
def met(p, a, y, b, n, f="north", sol=True):
    """Pose un objet s'il y a de la place, et un sol dessous."""
    if not vide(p, a, y, b) or sol and p.get(a, y-1, b) <= 1 and not (lambda q: p.y+y-1 <= H[I(*q)])(p.at(a, b)): NB[1] += 1; return False
    p.set(a, y, b, n if n[0] in "@c" and "[" in n or n == "cobweb" else ob(n, f)); NB[0] += 1; return True
def sur(p, y, L): [met(p, a, y, b, n, f) for a, b, n, f in L]
N_, S_, E_, O_ = "north", "south", "east", "west"
def salle(D, nom="chateau en ruine"):
    """La salle du trone. a < 0 : le mur de l'est ; a > 0 : celui de la cour. « north » regarde vers la porte, « south » vers le trone."""
    # --- le banquet interrompu, entre les piles de l'est : la longue table, ses bancs, ce que personne n'a debarrasse
    for b in range(8, 21):
        if b == 14: met(D, -7, 1, b, "table_cassee", E_); continue
        t = met(D, -7, 1, b, "table_chemin", E_); g = float(R_.random())
        if t: n = "vaisselle_vieille" if g < .5 else "chopes_biere" if g < .62 else "bougies" if g < .78 else None; n and met(D, -7, 2, b, n, (N_, S_, E_, O_)[int(R_.integers(4))], False)
        R_.random() < .62 and met(D, -6, 1, b, "banc_fort" if R_.random() < .7 else "chaise_renversee", O_); R_.random() < .55 and b not in (13, 14, 15) and met(D, -8, 1, b, "banc_fort", E_)
    sur(D, 1, [(-9, 9, "tonneau_couche", E_), (-9, 10, "tonneau_fort", E_), (-9, 19, "tonneau_casse", E_), (-7, 21, "chaise_renversee", S_), (-5, 17, "vaisselle_vieille", N_), (-9, 17, coffre(E_), E_), (-5, 11, "etoffe_tas", N_)])
    # --- le lustre de fer, tombe du toit, au milieu du passage de l'ouest
    met(D, 6, 1, 19, "lustre_tombe", N_)
    # --- la salle d'armes, contre le mur de l'est
    sur(D, 1, [(-15, 17, "ratelier_lances", E_), (-15, 18, "ratelier_lances", E_), (-15, 20, "armoire_armes", E_), (-15, 21, "armoire_armes", E_), (-15, 23, "tonneau_epees", E_), (-15, 24, coffre(E_), E_), (-15, 25, "armure", E_), (-15, 27, "armure", E_), (-15, 28, "ratelier_lances", E_), (-13, 23, "armes_sol", N_), (-14, 26, "bouclier_sol", N_), (-13, 28, "etoffe_tas", E_), (-14, 19, "boulets", N_)]); [met(D, -15, 3, b, n, E_, False) for b, n in ((17, "trophee_armes"), (20, "bouclier_roue"), (24, "trophee_armes"), (27, "bouclier_roue"))]
    # --- la bibliotheque, contre le mur de la cour
    for b in (18, 19, 20, 33, 34, 35): met(D, 15, 1, b, "etagere_livres_fort", O_) and R_.random() < .6 and met(D, 15, 2, b, "etagere_livres_fort", O_, False)
    sur(D, 1, [(15, 21, "tas_livres", O_), (14, 19, "livres_sol", N_), (13, 20, "livres_sol", E_), (14, 34, "livres_sol", S_), (15, 32, "globe_fort", O_), (14, 30, "bureau_fort", O_), (13, 30, "chaise_renversee", E_), (15, 28, "rouleaux_cartes", O_), (15, 24, coffre(O_), O_), (15, 25, "tas_livres", O_), (15, 36, "candelabre_fort", O_), (14, 36, coffre(O_), O_)]); met(D, 14, 2, 30, "livre_carte", O_, False)
    # --- la garde de pierre, de chaque cote de l'allee
    for a, b, n in ((-6, 3, "statue_chevalier"), (6, 3, "statue_brisee"), (-6, 24, "statue_brisee"), (6, 24, "statue_chevalier")): met(D, a, 1, b, "socle_fort", N_) and met(D, a, 2, b, n, E_ if a < 0 else O_, False)
    # --- la garde d'honneur : des chevaliers de pierre, a genoux devant le trone ; et la banniere du roi, sur les piles de la nef
    for a in (-5, 5):
        for b in (8, 11, 28, 31): v = D.get(a, 1, b); v > 1 and "statue" not in PAL[v] and "socle" not in PAL[v] and D.set(a, 1, b, "air"); met(D, a, 1, b, "chevalier_agenouille", S_)
    from repaires import loque
    for s in (-1, 1):
        for b in (6, 14, 22, 30):
            if min(D.get(s*10, y, b+u) for y in range(5, 12) for u in (-1, 0, 1)) > 1: [D.get(s*9, y, b+u) > 1 and D.set(s*9, y, b+u, "air") for y in range(5, 12) for u in (-1, 0, 1)]; loque(D, s*9, 5, b-1, "west" if s > 0 else "east", "loque_roi")
    # --- des armes tombees, un peu partout
    sur(D, 1, [(4, 9, "epee_plantee", N_), (-3, 22, "epee_plantee", E_), (7, 28, "bouclier_sol", N_), (8, 9, "armes_sol", E_), (12, 11, "bouclier_sol", S_), (5, 31, "armes_sol", S_), (-5, 31, "bouclier_sol", N_), (-12, 34, "etendard_brise", E_), (12, 27, "etoffe_tas", N_), (9, 3, "poutre_brisee", E_), (-11, 3, "caisse_cassee", N_), (-13, 4, "tonneau_casse", N_), (-14, 4, coffre(N_), N_), (-9, 33, "candelabre_fort", N_)])
    # --- l'estrade : ce que le roi gardait pres de lui
    sur(D, 7, [(-4, 45, "etoffe_tas", N_), (-4, 46, "etendard_plante", N_), (4, 46, "etendard_plante", N_), (-6, 46, "armure", N_), (-8, 46, "armure", N_), (-7, 45, "tonneau_epees", N_), (-8, 43, "bouclier_sol", E_), (-6, 43, "armes_sol", N_), (4, 45, "caisse_lingots", N_), (5, 46, "coffre_tresor", N_), (6, 46, coffre(N_, True), N_), (7, 46, "coffre_tresor", N_), (8, 46, "tonneau_argent", N_), (6, 45, "tas_or", N_), (7, 45, "tas_or", E_), (5, 45, "tas_or_petit", N_), (7, 44, "tas_or_petit", S_), (8, 45, "caisse_or", N_), (8, 44, "vaisselle_vieille", N_)])
    # --- la crypte du roi, creusee sous l'estrade : on y entre par le cote est, derriere une toile
    V_ = lambda a0, y0, b0, a1, y1, b1: D.box(a0, y0, b0, a1, y1, b1, "air"); V_(-6, 1, 41, 6, 4, 46); V_(-10, 1, 43, -7, 2, 43); D.set(-10, 3, 43, PF_esc("east")) if 0 else None; [D.box(a, 0, 41, a, 0, 46, "o:dallage_fort") for a in range(-10, 7)]
    for a in (-6, 6):
        for b in (41, 46): D.box(a, 1, b, a, 4, b, "o:pierre_fort")
    sur(D, 1, [(0, 43, "sarcophage_tete", N_), (0, 44, "sarcophage_pied", N_), (0, 46, "coussin_couronne", S_), (6, 43, coffre(O_, True), O_), (6, 44, coffre(O_), O_), (5, 46, "caisse_lingots", N_), (4, 46, "tas_or", N_), (3, 46, "coffre_tresor", N_), (2, 46, "tas_or", E_), (-2, 46, "tonneau_argent", N_), (-3, 46, "tas_or", N_), (-4, 46, "caisse_or", N_), (-5, 46, coffre(N_), N_), (5, 42, "tas_or_petit", N_), (5, 45, "tas_or", S_), (4, 45, "tas_or_petit", E_), (-3, 45, "tas_or_petit", S_), (2, 41, "candelabre_fort", S_), (-2, 41, "candelabre_fort", S_), (4, 41, "statue_chevalier", S_), (-4, 41, "statue_chevalier", S_), (3, 42, "bougies", N_), (-3, 42, "epee_plantee", N_)]); [met(D, a, 4, b, "cobweb", sol=False) for a, b in ((5, 46), (-5, 46), (5, 41), (-1, 46))]; met(D, -11, 2, 44, "cobweb", sol=False); piece(nom+" crypte", D, -4, 1, 43, 1)
def cour(p, nom="chateau en ruine"):
    # --- le camp des pillards, a l'abri du mur : ils n'en sont pas repartis
    met(p, 11, 1, 29, "campfire[facing=north,lit=true]"); sur(p, 1, [(11, 27, "tronc_banc", S_), (9, 29, "tronc_banc", E_), (11, 31, "tronc_banc", N_), (13, 29, "marmite", O_), (14, 32, "paillasse", N_), (14, 33, "paillasse_pied", N_) if 0 else (14, 33, "paillasse_pied", S_), (16, 32, "paillasse", N_), (16, 33, "paillasse_pied", S_), (16, 27, coffre(O_), O_), (16, 26, "caisse_fort", O_), (16, 28, "caisses_bachees", O_), (15, 26, "tonneau_fort", O_), (14, 26, "peau_tendue", S_), (12, 32, "luth_pose", N_), (9, 31, "vaisselle_vieille", N_), (13, 27, "botte_foin", E_), (12, 34, "etoffe_tas", N_), (10, 33, "armes_sol", E_)])
    # --- le dernier combat : la baliste tournee vers la porte, des armes au sol
    sur(p, 1, [(5, 19, "baliste", N_), (7, 20, "boulets", N_), (3, 20, "caisse_fort", N_), (-3, 14, "epee_plantee", N_), (2, 15, "bouclier_sol", N_), (-5, 17, "armes_sol", S_), (4, 27, "epee_plantee", E_), (-2, 45, "bouclier_sol", E_), (2, 49, "armes_sol", N_), (-11, 17, "charrette_vide", E_), (-13, 20, "caisse_cassee", N_), (-12, 15, "botte_foin", N_), (-16, 20, coffre(E_), E_), (-16, 21, "tonneau_fort", E_), (-16, 19, "caisse_fort", E_), (12, 47, "cloche_tombee", N_), (14, 47, "poutre_brisee", N_), (10, 49, "poutre_brisee", E_), (-13, 47, "statue_brisee", E_), (-16, 45, coffre(E_), E_), (-16, 46, "tas_livres", E_), (16, 52, coffre(O_), O_), (15, 53, "tonneau_casse", N_)])
    # --- le chatelet et le pont
    sur(p, 1, [(3, 4, "bouclier_sol", E_), (-3, 6, "armes_sol", N_), (2, 8, "epee_plantee", N_), (2, -18, "bouclier_sol", N_), (-2, -24, "armes_sol", E_), (3, -6, "epee_plantee", S_)])
    # --- les quatre maisons eventrees : chacune avait son metier
    M_ = dict(forge=((33, 18), 7, 12, [(6, 6, "foyer_forge", O_), (6, 7, "soufflet", O_), (6, 5, "bac_charbon", O_), (3, 6, "minecraft", O_), (-6, 6, "ratelier_outils", E_), (-6, 7, "tonneau_epees", E_), (4, 9, "lingots", N_), (-4, 11, "ratelier_lances", N_), (1, 3, "armes_sol", N_), (3, 11, coffre(N_), N_)]),
        cuisine=((34, 38), 8, 14, [(7, 6, "four_pain", O_), (7, 7, "four_pain", O_), (7, 9, "marmite", O_), (-7, 6, "table_boulanger", E_), (-7, 7, "sacs_farine", E_), (-7, 9, "tonneau_couche", E_), (4, 7, "banc_fort", N_), (1, 10, "table_cassee", N_), (-3, 9, "chaise_renversee", E_), (4, 13, coffre(N_), N_), (-4, 13, "jambons", N_), (2, 4, "vaisselle_vieille", N_)]),
        alchimie=((-34, 14), 8, 12, [(7, 6, "alambic", O_), (7, 7, "etabli_fort", O_), (7, 5, "etagere_haute", O_), (-7, 5, "etagere_livres_fort", E_), (-7, 6, "etagere_livres_fort", E_), (-7, 8, "globe_fort", E_), (3, 9, "livres_sol", N_), (-3, 4, "livres_sol", E_), (4, 11, coffre(N_), N_), (-4, 11, "rouleaux_cartes", N_), (3, 4, "tas_livres", E_), (-4, 8, "chevalet", E_)]),
        caserne=((-33, 34), 7, 14, [(6, 5, "lit_casse_tete", S_), (6, 4, "lit_casse_pied", S_), (6, 9, "lit_casse_tete", S_), (6, 8, "lit_casse_pied", S_), (-6, 5, "armoire_armes", E_), (-6, 6, "ratelier_lances", E_), (-6, 8, "armure", E_), (3, 9, "table_cartes_jeu", N_), (3, 10, "tabouret_fort", N_), (3, 13, coffre(N_), N_), (-3, 13, "etendard_brise", N_), (-2, 5, "bouclier_sol", E_), (4, 6, "etoffe_tas", N_)]))
    for m, ((a, b), w, l, L) in M_.items(): q = p.sub(a, 0, b); sur(q, 1, [o for o in L if o[2] != "minecraft"]); met(q, 2, 1, l//2+2, "anvil[facing=north]" if 0 else "candelabre_fort", N_); m == "alchimie" and met(q, 7, 2, 7, "mortier", O_, False); [met(q, s*(w-1), 4, t, "cobweb", sol=False) for s, t in ((1, 1), (-1, l-1))]
    # --- les terrasses du sud, le vieux puits
    sur(p, 1, [(-28, 88, "caisse_cassee", N_), (-33, 88, coffre(S_), S_), (-34, 88, "tonneau_fort", N_), (-39, 84, "baliste", O_), (-22, 70, "statue_brisee", N_), (-36, 62, "epee_plantee", E_)])
    # --- la tour : en bas la reserve, en haut le guetteur
    sur(p, 1, [(-41, 95, "tonneau_fort", N_), (-43, 93, coffre(N_), N_)])
    for a, b, n, f in ((-44, 96, coffre("north"), N_), (-40, 96, "longue_vue_rempart", S_), (-44, 92, "paillasse", E_), (-43, 96, "caisse_fort", N_), (-40, 92, "table_carte_g", N_)): met(p, a, 29, b, n, f)
def tout():
    D = P(357, 102, -324, 2); C0 = P(284, 98, -338, 3); assert D.at(0, 20) == (357, -344) and C0.at(8, 34) == (318, -346), (D.at(0, 20), C0.at(8, 34)); salle(D); cour(C0); print("vieux chateau :", NB[0], "objets,", NB[1], "sans place,", sum(int((V == i).sum()) for i, n in enumerate(PAL) if n[:8] == "@chateau"), "coffres")
