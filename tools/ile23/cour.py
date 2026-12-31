"""La haute cour derriere le donjon : le terrain d'exercice des pirates, le jardin du capitaine et son bassin, le potager et le kiosque."""
from lieux import *
from fort import DONJON, YD
def sentier(p, a0, b0, a1, b1):
    q = p.rect(a0, b0, a1, b1); USED[q] = True; T[q] = np.where(rnd[q] < .6, pid("o:pave_feuilles"), pid("o:pave_automne"))
def kiosque(p, a, b, y=0, r=3):
    """Un kiosque de bois : un plancher releve, huit poteaux, un toit d'or a quatre pans, une table ronde."""
    USED[p.rect(a-r-1, b-r-1, a+r+1, b+r+1)] = True; p.box(a-r, y+1, b-r, a+r, y+1, b+r, dal(PM)); p.murs(a-r, y+1, b-r, a+r, y+1, b+r, dal(PF)); h = 5
    for i in (-r, -1, 1, r):
        for k in (-r, r):
            for u, v in ((i, k), (k, i)): p.box(a+u, y+1, b+v, a+u, y+h, b+v, po() if abs(i) == r else BAR); abs(i) == r and p.set(a+u, y+1, b+v, PF)
    for i in (-r+1, r-1): [p.set(a+u, y+2, b+v, BAR) for u, v in ((i, r), (r, i), (-r, i), (i, -r))]
    p.murs(a-r, y+h+1, b-r, a+r, y+h+1, b+r, po("x")); [p.box(a+s, y+h+1, b-r+1, a+s, y+h+1, b+r-1, po("z")) for s in (-r, r)]; t = croupe(p, a-r, b-r, a+r, b+r, y+h+2); p.set(a, t+0, b, BAR); p.set(a, t+1, b, LAN); p.set(a, y+h+1, b, po("x")); [p.set(a+i, y+h+1, b, po("x")) for i in range(-r+1, r)]; p.set(a, y+h, b, LAP)
    p.set(a, y+2, b, ob("table_fort")); p.set(a, y+3, b, ob("coupe_fruits")); [p.set(a+i, y+2, b+k, ob("fauteuil", f)) for i, k, f in ((-1, 0, "east"), (1, 0, "west"))]
def cible(p, a, b, f):
    dx, dz, _ = COTE[{"north": "n", "south": "s", "east": "e", "west": "w"}[f]]; p.box(a, 1, b, a, 2, b, "hay_block[axis=y]"); p.set(a+dx, 2, b+dz, "target[power=0]") if 0 else p.set(a, 2, b, "target[power=0]"); p.set(a, 3, b, dal("o:planches_sombres")); [p.set(a+(s if dz else 0), 1, b+(s if dx else 0), "hay_block[axis=x]") for s in (-1, 1)]
def bassin(p, a, b, r=3):
    """Le bassin de pierre et son jet, au croisement des allees."""
    USED[p.rect(a-r-2, b-r-2, a+r+2, b+r+2)] = True
    for i in range(-r-2, r+3):
        for k in range(-r-2, r+3):
            d = (i*i+k*k)**.5
            if d < r+2.4: p.set(a+i, 0, b+k, DF if ha(.5) else "o:pave_feuilles")
            if d < r-.4: p.set(a+i, 0, b+k, PF); p.set(a+i, 1, b+k, "water")
            elif d < r+.6: p.set(a+i, 1, b+k, PF)
    p.box(a, 1, b, a, 3, b, PF); [p.set(a+i, 3, b+k, esc(PF, f, True)) for i, k, f in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south"))]; p.set(a, 4, b, "water"); p.set(a, 4, b, PF); p.set(a, 5, b, ob("grande_roue", "north")) if 0 else p.set(a, 5, b, LAN)
    [p.set(a+i, 4, b+k, "o:"+q) for i, k, q in ((1, 0, "fleurs_braise"), (-1, 0, "touffe_or"), (0, 1, "fleurs_corail"), (0, -1, "touffe_olive"))]
def cour_haute():
    p = P(0, YD, DONJON[3], 2); x0 = DONJON[2]
    sentier(p, -47, 24, 47, 25); sentier(p, -19, 24, -18, 54); sentier(p, 18, 24, 19, 54); sentier(p, -47, 42, 47, 43); sentier(p, -41, 4, -40, 25); sentier(p, 40, 4, 41, 25)
    # --- le terrain d'exercice, a l'ouest : le sable, les mannequins, les cibles, les armes
    a0, b0 = 34, 34
    for i in range(-12, 13):
        for k in range(-7, 8):
            d = (i/12.4)**2+(k/7.4)**2
            q = p.rect(a0+i, b0+k, a0+i, b0+k)
            if d < 1: T[q] = pid("o:terre_seche"); USED[q] = True
            elif d < 1.28 and not (abs(i) < 2 and 0): (T.__setitem__(q, pid(PF)), USED.__setitem__(q, True))
    [p.set(a0+i, 1, b0+k, ob("mannequin", f)) for i, k, f in ((-6, 3, "south"), (-2, 4, "south"), (2, 4, "south"), (6, 3, "south"))]; [cible(p, a0+i, b0-5, "north") for i in ()]
    for i in (-8, -4, 0, 4, 8): cible(p, a0+i, 47, "south") if 0 else None
    p.box(a0-12, 0, 45, a0+12, 0, 55, "o:terre_seche") if 0 else None
    # le pas de tir, tout au fond : quatre cibles contre le parapet, une barriere pour les tireurs
    q = p.rect(a0-13, 45, a0+13, 57); USED[q] = True; T[q] = pid("o:terre_automne"); [cible(p, a, 56, "north") for a in range(a0-9, a0+10, 6)]; [p.set(a, 1, 46, BAR) for a in range(a0-11, a0+12) if (a-a0) % 6 not in (0, 1)]; [p.set(a, 1, 45, ob("ratelier_lances" if a % 2 else "tonneau_fort", "south")) for a in (a0-12, a0-13, a0+12, a0+13)]
    # l'abri des armes et ses bancs, au nord du sable
    for a in (a0-6, a0-2, a0+2, a0+6): p.box(a, 1, 27, a, 3, 27, po())
    p.box(a0-6, 4, 27, a0+6, 4, 27, po("x")); [p.set(a0+i, 5, 27, dal(TO)) for i in range(-7, 8)]; [p.set(a0+i, 4, 26, esc(TO, "south")) for i in range(-7, 8)]; [p.set(a0+i, 4, 28, esc(TO, "north")) for i in range(-7, 8)]; USED[p.rect(a0-8, 26, a0+8, 29)] = True
    for i, n in ((-5, "ratelier_lances"), (-4, "armure"), (-3, "ratelier_lances"), (-1, "caisse_fort"), (0, "banc_dos"), (1, "caisse_fort"), (3, "ratelier_lances"), (4, "armure"), (5, "ratelier_lances")): p.set(a0+i, 1, 27, ob(n, "south"))
    [p.set(a0+i, 3, 28, ob("lanterne_pendue") if 0 else LAP) for i in (-4, 4)]; [mat(p, a0+s*14, 1, 34, 6, False) for s in (-1, 1)]; [lampadaire(p, a, b) for a, b in ((a0-13, 43), (a0+13, 27), (a0-13, 27), (a0+13, 41))]
    # --- le jardin du capitaine, a l'est : quatre parterres en croix autour du bassin
    a1, b1 = -34, 34; sentier(p, a1-13, b1-1, a1+13, b1+1); sentier(p, a1-1, 26, a1+1, 42); bassin(p, a1, b1)
    for s in (-1, 1):
        for t in (-1, 1):
            u0, u1 = sorted((a1+s*7, a1+s*12)); v0, v1 = sorted((b1+t*4, b1+t*7)); massif(p, u0, v0, u1, v1, L=("fleurs_braise", "fleurs_corail", "lavande", "fleurs_braise", "touffe_or", "lavande")); [p.set(a1+s*i, 1, b1+t*2, ob("banc_dos", "south" if t < 0 else "north")) for i in (8, 9)]; lampadaire(p, a1+s*6, b1+t*2)
    [poser_arbre(p, a, b, "moyen", c) for a, b, c in ((-46, 50, 0), (-36, 51, 3), (-27, 50, 1), (47, 20, 2), (-46, 20, 3))]; USED[p.rect(-48, 45, -22, 47)] = True; [p.set(a, 1, 46, ob("vigne_palissee")) for a in range(-47, -22) if a % 8 != 0]; [tablee(p, a, 48, 2) for a in (-42, -31)]
    # --- derriere le donjon : le potager, le kiosque, le tas de bois
    champ(p, -15, 46, -8, 54, "wheat"); champ(p, 8, 46, 15, 54, "citrouille"); champ(p, -5, 53, -1, 55, "choux", cloture=False) if 0 else None; kiosque(p, 0, 50); [p.set(a, 1, 56, ob("tas_bois" if a % 3 else "rondins")) for a in range(-6, 7)]; USED[p.rect(-7, 55, 7, 57)] = True
    cageots(p, 11, 44, 1, 3); cageots(p, -13, 44, 1, 3); [lampadaire(p, a, 41) for a in (-12, 12)]; puits(p, 14 if 0 else -22, 29) if 0 else None
    # devant, de part et d'autre de l'allee : des boulets, des caisses, la parade
    for s in (-1, 1): [p.libre(s*a, 1, 5, ob(n, "south")) for a, n in ((26, "canon"), (28, "boulets"), (33, "canon"), (35, "boulets"))]; [p.libre(s*48, 1, b, ob(n, "west" if s > 0 else "east")) for b, n in ((9, "caisse_fort"), (10, "tonneau_fort"), (11, "caisse_fort"), (14, "banc_dos"))]
