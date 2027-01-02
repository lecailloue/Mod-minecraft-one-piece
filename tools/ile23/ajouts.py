"""Ce qu'on ajoute a l'ile une fois qu'elle est finie : rien d'autre ne bouge (les hasards des autres sont deja tires), et world/Retouches.java peut le poser aussi dans les mondes d'avant.
Ici : la salle du roi dechu, dans le vieux chateau (world/TroneRoi.java)."""
import numpy as np
from flore import *
from kit import ob, drap
def roi():
    """Le repere de la salle : a, vers la cour (l'ouest) ; b, vers le trone (le nord) ; y = 0 : les dalles du sol."""
    P = lambda a, y, b: I(357-a, -324-b)+(102+y,); voit = lambda a, y, b: int(V[P(a, y, b)]); vide = lambda v: v <= 1 or PAL[v].startswith(("o:feuilles_tombees", "o:lierre", "o:liane", "cobweb", "o:grappe", "o:fissure", "o:loque", "o:gravats", "o:pierre_tombee", "o:armes_sol", "o:bouclier_sol"))
    def met(a, y, b, n): V[P(a, y, b)] = pid(n)
    x = [PAL[voit(0, 1, b)] for b in (43, 44)]; assert x[0].startswith("o:sarcophage") and voit(0, 1, 46) <= 1, (x, PAL[voit(0, 1, 46)])
    met(0, 1, 46, "o:coussin_couronne[facing=south]")
    for a in range(-6, 7):   # une seule couronne : celle qui trainait sur l'estrade s'en va
        for b in range(39, 47): PAL[voit(a, 7, b)].startswith("o:couronne_coussin") and met(a, 7, b, "o:etoffe_tas[facing=north]")
    n = [0, 0]
    for a in (-5, 5):   # la garde d'honneur, a genoux devant le trone
        for b in (8, 11, 28, 31):
            if vide(voit(a, 1, b)) and voit(a, 0, b) > 1: met(a, 1, b, "o:chevalier_agenouille[facing=north]"); n[0] += 1
    for s in (-1, 1):   # la banniere du roi, sur les piles de la nef ; a croit vers l'ouest, donc x diminue
        for b in (6, 14, 22, 30):
            if min(voit(s*10, y, b+u) for y in range(5, 12) for u in (-1, 0, 1)) <= 1: continue
            f = "east" if s > 0 else "west"; n[1] += 1   # elle regarde la nef
            for i in range(3):
                for j in range(7): k = 2-i if f == "east" else i; i_, k_, y_ = I(357-s*9, -324-b-1+k)+(102+11-j,); V[i_, k_, y_] = pid(f"o:loque_roi_{i}{j}[facing={f}]")
    print("la salle du roi :", n[0], "chevaliers,", n[1], "bannieres")
def tout():
    roi(); import arbre; arbre.tout()
