"""Tout ce qui est bati sur l'ile d'automne : la ville forte, le port, les lieux de la foret, puis les chemins qui les relient."""
from fort import *
from cour import cour_haute
import repaires as RP
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
Yp = lambda n: PADS[n][4]
ENTREES = {}   # l'endroit ou le chemin arrive a chaque lieu : (x, z)
def repaires(y):
    """Les quatre grands repaires : la prison, le chateau en ruine, la mine d'or, l'arbre colossal (repaires.py)."""
    RP.chateau(P(284, y("chateau"), -338, 3)); ENTREES["ruine"] = (256, -338); RP.mine_or(P(-398, y("mine_or"), -334, 2)); ENTREES["mine_or"] = (-398, -306); RP.prison(P(-316, y("prison")+3, -112, 2)); ENTREES["prison"] = (-316, -94); RP.colosse(444, y("arbre"), -132); ENTREES["arbre"] = (390, -132)
def port():
    """Le port : le quai de pierre et ses pontons, l'entrepot et sa grue, la taverne au tonneau geant, les maisons en deux rangs, la rampe d'escaliers."""
    y = 65; p = P(0, y, 0); q = p.rect(-68, 381, 80, 413); T[q] = np.where(rnd[q] < .75, pid("o:pave_feuilles"), pid("o:pave_automne")); U[q] = pid(PF); USED[q] = True; H[q] = y; WL[q] = 0
    for a in range(-68, 81):   # le bord du quai : pierre et pieux encordes
        p.set(a, 0, 413, PF); T[I(a, 413)] = pid(PF); a % 6 == 0 and p.set(a, 1, 413, ob("pieu_corde")); a % 12 == 0 and p.set(a, 2, 413, LAN); a % 6 == 3 and p.box(a, -8, 414, a, 0, 414, po())
    entrepot(P(56, y, 403, 2)); taverne_port(P(10, y, 399, 2)); V_ = [("maison du quai 1", -18, 400, dict(w=5, d=9, hs=(5, 5), ax="x", lucarne=True, balc=True)), ("poissonnerie", -34, 400, dict(w=5, d=8, hs=(5, 5), metier="boutique", ens="ancre", auv=(-5, 5))), ("maison du quai 2", -50, 400, dict(w=4, d=9, hs=(5, 5), auv=(1, 4), porte=-1)), ("maison du quai 3", -62, 400, dict(w=4, d=8, chem="w"))]
    for n, x, z, k in V_: logis(P(x, y, z, 2), n, **k)
    cages = [(-24, 408), (-42, 409), (-57, 409), (28, 408), (30, 409), (72, 410), (-10, 410)]; [cageots(p, a, b, 1, 2, (1, 0), ("poissons", "poissons", "pommes")) for a, b in cages]; [p.set(a, 1, b, ob("sechoir_poissons")) for a, b in ((-28, 410), (-46, 410), (-66, 408))]; [p.set(a, 1, b, ob("cordage")) for a, b in ((-20, 411), (8, 412), (40, 411))]; p.set(30, 1, 405, ob("ancre_fer")); [p.set(a, 1, 404, ob("filet_sec" if 0 else "rouleau_corde")) for a in (-27,)]
    # une charrette
    C_ = p.sub(26, 0, 401); C_.box(-1, 1, 0, 1, 1, 3, PM); [C_.set(s*2, 1, b, ob("roue_charrette", "east")) for s in (-1, 1) for b in (1,)]; [C_.set(a, 2, b, ob(n)) for a, b, n in ((-1, 0, "cageot_poissons"), (0, 1, "tonneau_fort"), (1, 2, "sacs_farine"), (0, 3, "cordage"))]
    # les pontons et les bateaux a voile rayee
    for x, L in ((-40, 22), (-6, 30), (34, 24), (66, 20)): quai(p, x-2, 414, x+2, 414+L, y=0, fond=9); p.set(x-2, 1, 414, "air"); [p.set(a, 1, 414, "air") for a in range(x-2, x+3)]; [p.set(a, 2, 414, "air") for a in range(x-2, x+3)]; [p.set(a, 1, 413, "air") for a in range(x-1, x+2)]; [p.set(a, 2, 413, "air") for a in range(x-1, x+2)]
    E = P(0, 62, 0); [bateau(E, a, b, L, True, 0) for a, b, L in ((-33, 428, 11), (2, 434, 13), (-14, 430, 9), (41, 430, 11), (59, 426, 9), (-48, 430, 9))]; bateau(E, 74, 424, 7, False, 0)
    grue(p, -4, 440, 1, 5, "e", h=7)
    # le rang du haut, sa rue, ses escaliers
    y2 = 71; p = P(0, y2, 0); q = p.rect(-54, 347, 70, 377); T[q] = np.where(rnd[q] < .5, pid("o:herbe_feuilles"), pid("o:herbe_automne")); U[q] = pid(PF); solide(p, -52, 372, 68, 377); [p.set(a, 1, 377, "spruce_fence") for a in range(-54, 71)]; U[p.rect(-54, 376, 70, 377)] = pid(PF)
    V_ = [(-46, dict(w=4, d=8, hs=(5, 5), porte=1)), (-31, dict(w=5, d=8, ax="x", lucarne=True)), (-15, dict(w=4, d=9, hs=(5, 5), auv=(-4, 4))), (8, dict(w=5, d=8, hs=(5, 5), ax="x", balc=True)), (24, dict(w=4, d=8, auv=(1, 4), porte=-1)), (39, dict(w=5, d=9, hs=(5, 5), ax="x", lucarne=True)), (55, dict(w=4, d=8, hs=(5, 5), ban=True))]
    for i, (x, k) in enumerate(V_): logis(P(x, y2, 371, 2), f"maison du port {i+1}", **k)
    for c in (-4, 48): 
        for k in range(6): [(P(0, 65, 0).set(a, 6-k, 378+k, esc(PF, "north")), P(0, 65, 0).box(a, 0, 378+k, a, 5-k, 378+k, PF), P(0, 65, 0).box(a, 7-k, 378+k, a, 11, 378+k, "air")) for a in range(c-2, c+3)]; [(P(0, 65, 0).box(a, 0, 378+k, a, 7-k, 378+k, PF)) for a in (c-3, c+3)]
        [p.set(a, 1, 377, "air") for a in range(c-2, c+3)]; [(p.set(a, 1, 377, PF), p.set(a, 2, 377, LAN)) for a in (c-3, c+3)]; USED[p.rect(c-3, 377, c+3, 384)] = True; H[p.rect(c-3, 378, c+3, 384)] = 65
    [lampadaire(p, a, 374) for a in (-38, -22, 16, 32, 62)]; [lampadaire(P(0, 65, 0), a, 409) for a in (-52, -28, -12, 24, 44, 70)]; ENTREES["port"] = (-4, 372)
    # le chantier et sa cale
    chantier(P(-122, 65, 402, 2)); q = P(0, 65, 0).rect(-148, 382, -96, 426); U[q] = pid(PF); quai(P(0, 65, 0), -118, 426, -98, 432, y=0, fond=9); quai(P(0, 65, 0), -140, 426, -138, 440, y=0, fond=9); bateau(E, -131, 436, 11, True, 0); bateau(E, -106, 440, 13, True, 0); ENTREES["chantier"] = (-96, 414)
def pecheurs():
    """Le village des pecheurs, en gradins : sept petites maisons, des filets, des sechoirs, des pontons et des barques."""
    a, b = PADS["pecheurs"], PADS["pecheurs_haut"]; y, y2 = a[4], b[4]; p, q = P(0, y, 0), P(0, y2, 0); s = p.rect(180, 382, 240, 410); U[s] = pid(PF); solide(p, 182, 399, 238, 409); solide(q, 186, 374, 242, 379); [q.set(x, 1, 380, "spruce_fence") for x in range(184, 245) if abs(x-212) > 2]; H[q.rect(209, 380, 215, 381)] = y2
    for i, (P_, x, z, k) in enumerate([(p, 190, 397, dict(w=4, d=7)), (p, 203, 397, dict(w=4, d=8, ax="x", chem="w")), (p, 222, 397, dict(w=4, d=7, ban=True, porte=1)), (p, 235, 397, dict(w=4, d=8, hs=(5, 5))), (q, 192, 373, dict(w=4, d=8, hs=(5, 5), porte=1)), (q, 206, 373, dict(w=4, d=7)), (q, 221, 373, dict(w=4, d=8, hs=(5, 5), ax="x", lucarne=True)), (q, 236, 373, dict(w=4, d=7, chem="w"))]): logis(P(x, P_.y, z, 2), f"pecheur {i+1}", **k)
    for k in range(y2-y): [(p.set(c, y2-y-k, 381+k, esc(PF, "north")), p.box(c, 0, 381+k, c, y2-y-k-1, 381+k, PF), p.box(c, y2-y-k+1, 381+k, c, y2-y+4, 381+k, "air")) for c in range(210, 215)]; [p.box(c, 0, 381+k, c, y2-y-k+1, 381+k, PF) for c in (209, 215)]
    USED[p.rect(208, 380, 216, 390)] = True; H[p.rect(209, 381, 215, 388)] = y; [p.set(c, 1, 404, ob("sechoir_poissons")) for c in (196, 198, 212, 229)]; [cageots(p, c, 407, 1, 2, (1, 0), ("poissons",)) for c in (186, 206, 224)]; [lampadaire(p, c, 402) for c in (184, 213, 239)]
    for x, L in ((194, 20), (226, 22)):
        quai(P(0, y-1, 0), x-2, 411, x+2, 411+L, y=0, fond=9); [p.box(c, 0, 411, c, 4, 411, "air") for c in range(x-2, x+3)]; [p.set(c, 0, 410, esc(PM, "north")) for c in range(x-1, x+2)]
    E = P(0, 62, 0); [bateau(E, a_, b_, L, v, 0) for a_, b_, L, v in ((187, 424, 9, True), (201, 428, 9, True), (219, 424, 7, False), (234, 430, 11, True))]; ENTREES["pecheurs"] = (180, 404)
def lieux():
    """Chaque lieu a sa place, tourne vers son chemin."""
    y = Yp
    mine(P(-88, y("mine"), -314, 2)); ENTREES["mine"] = (-88, -298); chasse(P(65, y("chasse"), -297, 2)); ENTREES["chasse"] = (65, -285); repaires(y)
    moulin(P(322, y("moulin"), -78, 3)); ENTREES["moulin"] = (314, -82); ferme(P(334, y("ferme"), 28, 3)); ENTREES["ferme"] = (323, 28); ecuries(P(246, y("ecuries"), 118, 2)); ENTREES["ecuries"] = (246, 134); vigne(P(384, y("vigne"), 180, 2)); ENTREES["vigne"] = (384, 193)
    scierie(P(-195, y("scierie"), 119, 2)); ENTREES["scierie"] = (-182, 128); auberge_riviere(P(209, y("auberge"), 254, 3)); pont_pierre(P(180, y("auberge"), 264), 13, 2, 2); ENTREES["auberge"] = (166, 264); ENTREES["auberge est"] = (228, 264)
    vigie(P(-436, y("vigie"), 158)); ENTREES["vigie"] = (-436, 148); camp(P(-372, y("camp"), 31)); ENTREES["camp"] = (-372, 8); moulin_eau(P(166, y("moulin_eau"), -84)); ENTREES["moulin_eau"] = (170, -98); phare(P(367, y("phare"), 402)); ENTREES["phare"] = (366, 388); capitaine(P(-296, y("capitaine"), 382)); ENTREES["capitaine"] = (-296, 370)
    pont_fort(P(PONT[0], PONT[4], PONT[1])); ENTREES["pont est"] = (PONT[0]+36, PONT[1]); ENTREES["pont ouest"] = (PONT[0]-36, PONT[1])
    # le hameau des trois maisons autour du puits, la plus haute au bout d'un escalier de pierre
    p = P(92, y("hameau"), -176, 2); solide(p, -20, -16, 20, 6); puits(p, 0, -5); logis(p.sub(14, 0, 0, 1 if 0 else 0), "hameau est", w=4, d=8, ban=True, porte=0); logis(p.sub(-14, 0, 0), "hameau ouest", w=4, d=8, auv=(1, 4), porte=-1); p.box(-8, 0, 8, 8, 6, 22, PF); p.box(-7, 6, 9, 7, 6, 21, "o:pave_feuilles"); USED[p.rect(-9, 0, 9, 23)] = True; degres(p, -2, 1, 6, 7, 1, PF); [p.box(a, 1, b, a, max(1, min(7, b+1)), b, PF) for a in (-3, 2) for b in range(2, 8)]; logis(p.sub(0, 6, 11), "hameau du haut", w=5, d=8, hs=(5,), ax="x", lucarne=True, sol=0); [p.set(a, 7, 8, "spruce_fence") for a in range(-8, 9) if a not in (-2, -1, 0, 1)]; [borne_l(p, a, -13) for a in (-6, 6)]; massif(p, 8, -13, 13, -11); massif(p, -13, -13, -8, -11); ENTREES["hameau"] = (92, -161)
    # le bourg de la route, son auberge a l'enseigne et sa fontaine
    p = P(-28, y("bourg"), 262); solide(p, -32, -4, 32, 4); solide(p, -3, -25, 3, 25); puits(p, 9, -9) if 0 else puits(p, 10, 0)
    for i, (a, b, r, k) in enumerate([(-24, -6, 2, dict(w=4, d=8, hs=(5, 5), porte=1)), (-10, -6, 2, dict(w=4, d=9, auv=(-4, -1), porte=1)), (22, -6, 2, dict(w=5, d=9, hs=(5, 5), ax="x", lucarne=True, balc=True)), (-24, 6, 0, dict(w=5, d=9, ax="x", chem="w", lucarne=True)), (-9, 6, 0, dict(w=4, d=9, hs=(5, 5), metier="boutique", ens="roue", auv=(-4, 4))), (25, 6, 0, dict(w=4, d=8, hs=(5, 5)))]): logis(p.sub(a, 0, b, r), f"bourg {i+1}", **k)
    M = Maison(p, 6, 7, 18, 16, 0, (5, 5)); M.toit("x"); M.aile("n", 9, 15); M.porte("n", 12); M.balcon("n", 6, 18, 1, 2, False, porte=12); M.fen("n", 8, 1); M.fen("n", 15, 1); M.fen("n", 8, 0, fleurs=False); M.fen("n", 15, 0, fleurs=False); p.box(4, 1, 5, 4, 6, 5, po()); p.box(4, 6, 3, 4, 6, 5, po("z")); p.set(4, 5, 4, ob("enseigne2_chope", "east")) if 0 else p.set(4, 5, 4, ob("enseigne2_chope", "north")); q = Piece(p, 7, 8, 17, 15, 0, 5, [("n", 12)], [(a, b) for a in range(7, 13) for b in (14, 15)]); M.escalier(7, 15, "e", 0); i_taverne(q, "w", "e"); i_chambre(Piece(p, 7, 8, 17, 15, 5, 5, [("n", 12)], [(a, b) for a in range(7, 14) for b in (14, 15)]), "e"); piece("auberge du bourg", p, 12, 1, 9, 2); cheminee(p, 16, 13, 10, M.faite+2, 2); [lampadaire(p, a, b) for a, b in ((-30, -4), (-16, 4), (4, -5), (17, -4), (31, 4))]; ENTREES["bourg"] = (-28, 237); ENTREES["bourg sud"] = (-28, 287); champ(p, -31, -24, -20, -18, "wheat"); champ(p, -16, -24, -6, -18, "citrouille"); champ(p, 8, -24, 18, -18, "tomates"); champ(p, 21, -24, 31, -18, "carrots")
    # le hameau des bucherons
    p = P(-330, y("bucherons"), 238); solide(p, -22, -3, 22, 3); solide(p, -2, -19, 2, 19)
    for i, (a, b, r, k) in enumerate([(-14, -5, 2, dict(w=4, d=8, porte=1)), (13, -5, 2, dict(w=5, d=9, ax="x", lucarne=True, hs=(5, 5), balc=True)), (-13, 5, 0, dict(w=5, d=9, ax="x", chem="w")), (12, 5, 0, dict(w=4, d=9, hs=(5, 5), metier="entrepot", ens="marteau"))]): logis(p.sub(a, 0, b, r), f"bucheron {i+1}", **k)
    [p.set(a, h, b, ob("tas_bois")) for a, b in ((4, 6), (5, 6), (4, 7), (-20, 12), (-21, 12)) for h in (1, 2)]; [p.set(a, 1, b, ob(n)) for a, b, n in ((4, -6, "billot_hache"), (-5, 5, "rondins"), (-5, 6, "rondins"), (-6, 6, "rondins"), (-4, -6, "planches_pile"), (20, 6, "billot_hache"))]; [borne_l(p, a, b) for a, b in ((-20, -4), (20, 4), (3, -14), (-3, 14))]; ENTREES["bucherons"] = (-330, 220); ENTREES["bucherons est"] = (-307, 238); ENTREES["bucherons sud"] = (-330, 256)
def arche(x, z, y=61):
    """L'arche de roche au large du cap : deux piles en gradins de cubes, une voute epaisse, l'herbe et quelques arbres dessus."""
    c = 3
    for u in range(-27, 28, c):
        for v in range(-9, 10, c):
            r = float(hsh(np.array(u+99), np.array(v+99), 91)); r2 = float(hsh(np.array(u+9), np.array(v+199), 92)); e = max(0, abs(v)-4); haut = 27-.021*u*u*(1 if abs(u) < 20 else 1.7)-e*1.4+3*r; vide = 17.5*np.sqrt(max(0, 1-(u/13.5)**2)) if abs(u) < 13.5 else 0; bas = -30 if vide == 0 else vide+2*r2-1
            if haut <= bas+1: continue
            for i in range(c):
                for k in range(c):
                    a, b = I(x+u+i, z+v+k); y0, y1 = int(max(H[a, b]+1, y+bas)) if vide else int(H[a, b])+1, int(y+haut)
                    if y1 > y0: V[a, b, y0:y1] = pid("o:roc_gris"); V[a, b, y1] = pid(tire(["o:gazon_feuilles_roc", "o:mousse_roc", "o:gazon_or_roc", "o:roc_moussu", "o:litiere_rouge_roc"])); USED[a, b] = True; ha(.3) and V[a, b, y1+1] == 0 and V[a, b].__setitem__(y1+1, pid("o:"+tire(["touffe_olive", "touffe_or", "touffe_olive_basse"])))
    for u, v, g, co in ((-18, 0, "tordu", 0), (-4, 1, "petit", 2), (6, -2, "petit", 1), (17, 1, "tordu", 0), (-11, -3, "buisson", 3), (12, 3, "buisson", 1)):
        a, b = I(x+u, z+v); y_ = int(np.flatnonzero(V[a, b] > 1).max()); planter(g, x+u, z+v, co, y=y_)
    for _ in range(140):
        a, b = I(x+RK.integers(-26, 27), z+RK.integers(-12, 13))
        for f, (dx, dz) in D4.items():
            t = np.flatnonzero(V[a+dx, b+dz] == pid("o:roc_gris"))
            if len(t) and V[a, b, t.max()] == 0: h = int(RK.integers(2, 8)); [V.__setitem__((a, b, t.max()-j), pid(f"o:{'liane_or' if j < h-1 else 'liane_or_bout'}[facing={f}]")) for j in range(h) if V[a, b, t.max()-j] == 0 and t.max()-j > 63]; break
def grotte(x, z, dx, dz):
    """La grotte de la mer : une grande bouche en gradins, un bassin qui entre jusqu'au fond, une petite plage, des lanternes et un tresor."""
    ux, uz = dx, dz
    for t in range(-4, 34):
        for s in range(-15, 16):
            f = max(0, t)/33; w = (11-5*f)*(1+.18*np.sin(t*.5+s*.1)); h = (13-7*f)*np.sqrt(max(0, 1-(s/w)**2)) if abs(s) < w else 0
            if h < 1: continue
            a, b = I(x+ux*t-uz*s, z+uz*t+ux*s); y0 = 60 if t < 20 or abs(s) > 3 else 62; pr = f; sol_ = 62 if (t > 24 or s > w*.45) else 59; H0 = int(H[a, b]); top = 63+int(3*np.floor(h/3+.4))
            if H0 < 64 and t < 3: continue
            m = max(H0, top+4); V[a, b, sol_+1:top+1] = 1; V[a, b, sol_+1:63] = 2 if sol_ < 62 else 1; V[a, b, sol_] = pid("o:sable_roux" if sol_ == 62 and ha(.8) else "o:galets_automne"); V[a, b, sol_-2:sol_] = pid("o:roc_sombre"); USED[a, b] = True
            for y in range(top+1, min(top+3, H0+1)): V[a, b, y] = pid("o:roc_sombre")
    for t, s, n in ((26, 0, "@chest"), (27, 3, "o:tonneau_fort[facing=north]"), (28, -2, "o:coffre_tresor[facing=north]"), (22, 4, "o:caisse_fort[facing=north]"), (12, 6, LAN), (22, -3, LAN), (29, 1, LAN), (6, 7, LAN)): a, b = I(x+ux*t-uz*s, z+uz*t+ux*s); y = next((y for y in range(58, 70) if V[a, b, y] > 2 and V[a, b, y+1] <= 1), None); y and V[a, b].__setitem__(y+1, pid(n))
def bois_flotte():
    """Des troncs blanchis et des rochers sur les plages, comme sur l'image."""
    g = np.argwhere((plage > .7) & (GEN != 2) & (S > 6) & (S < LAR-4) & (WL == 0) & ~USED & (H < 67)); n = 0
    for i, k in RK.permutation(g)[:4000]:
        if n > 46: break
        if USED[i-7:i+8, k-7:k+8].any(): continue
        ax = tire("xz"); L = int(RK.integers(3, 7))
        for j in range(L): a, b = (i+j, k) if ax == "x" else (i, k+j); V[a, b, H[a, b]+1] = pid(f"o:tronc_sombre[axis={ax}]"); USED[a, b] = True
        if ha(.35): a, b = (i+2, k) if ax == "x" else (i, k+2); [V.__setitem__((a+(j if ax == "z" else 0), b+(j if ax == "x" else 0), H[a, b]+2), pid(f"o:tronc_sombre[axis={'x' if ax == 'z' else 'z'}]")) for j in range(-2, 3)]
        n += 1
    print("bois flotte", n)
# ------------------------------------------------------------------ les chemins
LIENS = [("porte", "bourg"), ("bourg sud", "port"), ("port", "chantier"), ("port", "pecheurs"), ("pecheurs", "phare"), ("bourg", "pont est"), ("pont ouest", "bucherons est"), ("bucherons sud", "capitaine"), ("bucherons", "vigie"), ("bucherons", "camp"), ("vigie", "camp"), ("porte", "scierie"), ("porte", "auberge"), ("auberge est", "ecuries"), ("ecuries", "vigne"), ("ecuries", "ferme"), ("ferme", "moulin"), ("moulin", "moulin_eau"), ("moulin_eau", "hameau"), ("hameau", "chasse"), ("chasse", "mine"), ("mine", "chute"), ("scierie", "lac"), ("lac", "chute"), ("chute", "hameau"), ("lac", "prison"), ("camp", "prison"), ("prison", "mine_or"), ("moulin", "arbre"), ("arbre", "ruine"), ("hameau", "ruine"), ("ruine", "arche"), ("chasse", "crique"), ("vigne", "plage est"), ("ferme", "plage est"), ("bucherons sud", "plage ouest"), ("camp", "grotte"), ("auberge est", "vigne"), ("phare", "vigne"), ("moulin_eau", "porte est" if 0 else "ferme")]
ENTREES.update({"porte": (0, 166), "chute": (-116, -146), "lac": (-176, -8), "arche": (440, -330), "crique": (70, -438), "plage est": (408, 92), "plage ouest": (-352, 296), "grotte": (-436, -84)})
TRACES = {}; CHEMIN = np.zeros((N, N), bool)
def routes():
    """Des chemins de paves et de feuilles mortes : le trace le moins raide, adouci par demi-marches, des marches de pierre, des ponts de bois sur les ruisseaux, des lanternes."""
    global H
    c = 4; n = N//c; g = lambda a: a[c//2::c, c//2::c]; h = g(H).astype(float); eau = g(nd.maximum_filter(WL, 3) > 0) | (g(S) < 3); occ = g(nd.binary_dilation(USED, iterations=2)); rai = g(nd.maximum_filter(chute, 5)); idx = np.arange(n*n).reshape(n, n); I_, J_, W_ = [], [], []
    pas = {}
    for dx, dz in ((1, 0), (0, 1), (1, 1), (1, -1)):
        a = (slice(0, n-dx), slice(max(0, -dz), n-max(0, dz))); b = (slice(dx, n), slice(max(0, dz), n+min(0, dz))); L = np.hypot(dx, dz); dh = np.abs(h[a]-h[b])/(c*L); w = L*(1+9*dh**1.6+.35*np.minimum(rai[b], 8)*.4)+L*30*(eau[a] | eau[b])+L*26*(occ[a] | occ[b])+(g(S)[b] < 0)*400; I_.append(idx[a].ravel()); J_.append(idx[b].ravel()); W_.append(w.ravel())
    I_, J_, W_ = map(np.concatenate, (I_, J_, W_)); vu = np.zeros((N, N), bool); neuf = {}; libreU = USED.copy(); larg = np.zeros((N, N), np.float32); cible = np.full((N, N), np.nan, np.float32); ponts = []
    fait = np.zeros(n*n, bool)
    for a, b in LIENS:
        if a not in ENTREES or b not in ENTREES: print("  lien inconnu", a, b); continue
        W2 = W_*np.where(fait[I_] & fait[J_], .35, 1); G = coo_matrix((W2, (I_, J_)), (n*n, n*n)).tocsr(); f = lambda q: idx[min(n-1, max(0, (int(q[0])-X0)//c)), min(n-1, max(0, (int(q[1])-Z0)//c))]; s, t = f(ENTREES[a]), f(ENTREES[b]); d, pr = dijkstra(G, directed=False, indices=s, return_predecessors=True); q = [t]
        while q[-1] != s and pr[q[-1]] >= 0: q.append(pr[q[-1]])
        q = q[::-1]; fait[q] = True; pts = np.array([ENTREES[a]]+[((k//n)*c+c//2+X0, (k % n)*c+c//2+Z0) for k in q[1:-1]]+[ENTREES[b]], float); s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; u = np.arange(0, s_[-1], .5)
        P_ = np.stack([nd.gaussian_filter1d(np.interp(u, s_, pts[:, j]), 7, mode="nearest") for j in (0, 1)], 1); P_[0], P_[-1] = pts[0], pts[-1]; TRACES[a+" - "+b] = P_
        ii, kk = np.clip(np.rint(P_[:, 0]).astype(int)-X0, 3, N-4), np.clip(np.rint(P_[:, 1]).astype(int)-Z0, 3, N-4); z = H[ii, kk].astype(float); deja = ~np.isnan(cible[ii, kk]); z = np.where(deja, cible[ii, kk], z); w = WL[ii, kk]; z = np.where(w > 0, w+1.5, z); fixe = libreU[ii, kk] | deja
        # la hauteur : lissee, jamais plus de 1 bloc pour 2
        zz = nd.gaussian_filter1d(z, 9, mode="nearest"); zz = np.where(fixe, z, zz)
        for _ in range(400):
            av = zz.copy(); m_ = np.r_[zz[1:], zz[-1]]; l_ = np.r_[zz[0], zz[:-1]]; mi, ma = np.maximum(m_, l_)-.27, np.minimum(m_, l_)+.27; ok = ~fixe; zz[ok] = np.where(zz[ok] > ma[ok], np.maximum(ma[ok], zz[ok]-.5), np.where(zz[ok] < mi[ok], np.minimum(mi[ok], zz[ok]+.5), zz[ok]))
            if np.abs(zz-av).max() < .01: break
        for (x, y_), hh, o_, we in zip(P_, zz, libreU[ii, kk], w):
            i, k = int(round(x))-X0, int(round(y_))-Z0; r = 2.35+.5*float(noise(np.array(x/9.), np.array(y_/9.), 2391))
            for e in range(-9, 10):
                for f_ in range(-9, 10):
                    a_, b_ = i+e, k+f_
                    if not (2 < a_ < N-3 and 2 < b_ < N-3) or libreU[a_, b_]: continue
                    dd = np.hypot(a_+X0-x, b_+Z0-y_); key = (a_, b_)
                    if dd < 9 and (key not in neuf or dd < neuf[key][0]): neuf[key] = (dd, hh, r)
    pav = np.zeros((N, N), np.int8)
    for (i, k), (dd, hh, r) in neuf.items():
        if WL[i, k] > 0 or S[i, k] < 1:
            if dd < 2.2 and (WL[i, k] > 0 or 130 < i+X0 < 200): ponts.append((i, k, hh, dd))
            continue
        if dd <= r+.6: H[i, k], DEMI[i, k] = (int(np.floor(hh+.25)), (hh+.25) % 1 >= .5); pav[i, k] = 1; cible[i, k] = hh
        else:
            m = (dd-r-.6)*1.15+.6; v = float(np.clip(H[i, k], hh-m, hh+m+.4))
            if abs(v-H[i, k]) > .6: H[i, k] = int(round(v)); DEMI[i, k] = False
    r2 = nd.gaussian_filter(rnd, 1.0); r2 = (r2-r2.mean())/r2.std(); m = pav > 0; bord = nd.distance_transform_edt(pav > 0) < 1.6; T[m] = np.where(rnd[m] < .62, pid("o:pave_feuilles"), pid("o:pave_automne")); q = m & (r2 > 1.0); T[q] = pid("o:terre_automne"); q = m & bord & (rnd < .55); T[q] = np.where(rnd[q] < .2, pid("o:herbe_feuilles"), pid("o:terre_automne")); USED[m] = True; ROC[m] = False; CHEMIN[m] = True
    # les ponts de planches
    vus = {}
    for i, k, hh, dd in ponts:
        if (i, k) not in vus or dd < vus[(i, k)][1]: vus[(i, k)] = (hh, dd)
    tab = np.zeros((N, N), bool)
    for (i, k), (hh, dd) in vus.items(): tab[i, k] = True
    for (i, k), (hh, dd) in vus.items():
        y = int(np.floor(hh+.25)); y = max(y, int(WL[i, k])+1); V[i, k, y] = pid(PM); V[i, k, y+1:y+4] = 1; USED[i, k] = True
        if dd > 1.35 and not (tab[i+1, k] and tab[i-1, k] and tab[i, k+1] and tab[i, k-1]): V[i, k, y+1] = pid("spruce_fence"); (i+k) % 5 == 0 and (V[i, k].__setitem__(y+1, pid(po())), V[i, k].__setitem__(y+2, pid(LAN)), V[i, k].__setitem__(slice(max(int(H[i, k])+1, y-12), y), pid(po())))
    # des lanternes, des bancs et des barrieres le long du chemin
    n_ = 0
    for nom, P_ in TRACES.items():
        for t in range(36, len(P_)-20, 46):
            (x, z), (x2, z2) = P_[t], P_[t+2]; L = max(.1, np.hypot(x2-x, z2-z)); s = 1 if (t//46) % 2 else -1; i, k = I(x-(z2-z)/L*3.9*s, z+(x2-x)/L*3.9*s)
            if USED[i, k] or WL[i, k] or S[i, k] < 4 or V[i, k, H[i, k]+1] > 1: continue
            p = P(i+X0, int(H[i, k]), k+Z0); USED[i, k] = True; DEMI[i, k] = False; q = RK.random()
            if q < .55: borne_l(p, 0, 0)
            elif q < .85: lampadaire(p, 0, 0)
            else: p.set(0, 1, 0, ob("tonneau_fort")); p.set(0, 2, 0, LAN)
            n_ += 1
    print("chemins", int(m.sum()), "cases,", len(vus), "de pont,", n_, "lanternes")
def tout():
    enceinte(); donjon(); ville(); cour_haute(); porte_ville(); port(); pecheurs(); lieux(); arche(486, -356); grotte(-452, -92, 1, 0); bois_flotte(); [garnir(q) for q in PIECES]; print("pieces", len(PIECES)); import vie; vie.tout(sys.modules[__name__]); import morts; morts.tout(); routes(); vieillir()
    # l'herbe des lieux batis n'est pas nue : les plantes y poussent partout ou rien n'est construit
    haut = np.zeros((N, N), bool)
    for j in range(1, 5): haut |= np.take_along_axis(V, np.minimum(H.astype(int)+j, NY-1)[..., None], 2)[..., 0] > 1
    libre = USED & ~DEDANS & np.isin(T, [pid("o:"+q) for q in ("herbe_feuilles", "herbe_automne", "herbe_or", "litiere_orange", "litiere_rouge")]) & ~nd.maximum_filter(haut, 3) & ~nd.maximum_filter(CHEMIN, 3); USED[libre] = False; print("herbe rendue aux plantes", int(libre.sum()))
