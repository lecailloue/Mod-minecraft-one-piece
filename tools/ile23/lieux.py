"""Les lieux de l'ile d'automne : la mine d'or, le pavillon de chasse, la porte en ruine, le pont fort, le chantier naval, l'entrepot, le phare, le fort du capitaine..."""
from batiments import *
def colline(p, a, b, h, m="o:roc_gris"): p.box(a, 0, b, a, h, b, m)
def ferme_bois(p, a0, a1, b, y, m="sombre"):
    """Une ferme de charpente : entrait, poinçon, arbaletriers."""
    p.box(a0, y, b, a1, y, b, po("x", m)); n = (a1-a0)//2; c = (a0+a1)//2; p.box(c, y+1, b, c, y+n, b, po("y", m))
def bateau(p, a, b, L=9, voile=True, y=0, d="z", charge=True):
    """Une barque a voile rayee : coque de planches miel relevee aux deux bouts. L : longueur ; y : la ligne d'eau (dernier bloc d'eau)."""
    Q = p.sub(a, y, b, 0 if d == "z" else 1); h = L//2
    for k in range(-h, h+1):
        w = 2 if abs(k) <= h-3 else 1 if abs(k) <= h-1 else 0; r = 1 if abs(k) >= h-1 else 0
        for i in range(-w, w+1): Q.set(i, 0, k, PM if abs(i) < w or w == 0 else esc(PM, "west" if i > 0 else "east", True)); Q.box(i, 1, k, i, 6, k, "air")
        for i in {-w, w}: Q.set(i, 1, k, PM if r or abs(k) == h-2 else dal(PM) if 0 else "o:planches_miel_dalle[type=bottom]" if abs(k) < h-3 and k % 3 == 0 else PM); r and abs(k) == h and Q.set(i, 2, k, PM)
        if w == 0: Q.set(0, 1, k, PM)
    Q.set(0, 2, -h, "o:poteau_fin[facing=north]") if 0 else None; Q.set(0, 1, h-3, ob("cageot_poissons")) if charge else None; charge and Q.set(1, 1, h-3, ob("cordage")); Q.set(0, 2, h, LAN) if not 0 else None
    if voile:
        m = L; Q.box(0, 1, -1, 0, m, -1, "o:poteau_fin[facing=north]"); Q.set(0, m+1, -1, LAN) if 0 else None; Q.box(-3, m-1, -1, 3, m-1, -1, po("x", "miel")); Q.box(0, m-1, -1, 0, m-1, -1, po("x", "miel"))
        for i in range(-3, 4):
            c = EC if i % 2 else RU
            for j in range(3, m-1): bomb = 1 if 3 < j < m-2 else 0; Q.set(i, j, -1-bomb, c) if not (i == 0 and bomb == 0) else None
    q = Q.rect(-3, -h, 3, h); USED[q] = True
def chasse(p, nom="chasse"):
    """Le pavillon de chasse : grand toit, banniere au cerf, porche de bois, bucher, billot et peaux tendues."""
    sol_autour(p, -8, -9, 9, -1); M = Maison(p, -5, 0, 5, 11, 1, (5,)); t = M.toit("z", dy=0); M.fen("n", -1, 0, 3, 2); drap(p, -1, 7, -1, "north", "ban_cerf", 2, 3) if 0 else drap(p, 0, 6, -1, "north", "ban_cerf", 2, 3) if 0 else drap(p, -1, 6, -1, "north", "ban_cerf", 2, 3); [M.lampe("n", u, 4) for u in (-4, 4)]
    # le porche a gauche (vers +a), son plancher, ses marches
    p.box(6, 0, 0, 11, 0, 11, PF); p.box(6, 1, 0, 11, 1, 11, PM); appentis(p, 0-1, 12, 6, 6, 6, "e"); [p.box(11, 1, b, 11, 3, b, po()) for b in (0, 4, 8, 11)]; [p.set(11, 2, b, BAR) for b in range(1, 11) if p.get(11, 2, b) <= 1]; [p.set(a, 2, 11, BAR) for a in range(6, 11)]; M.porte("e", 3); degres(p, 7, 9, 1, -1, m=PM); [p.set(a, 4, 1, LAP) for a in (8,)]; p.set(8, 4, 6, LAP); tablee(p, 8, 8, 2, 2); [p.set(a, 2, 0, BAR) for a in (6, 10)]; USED[p.rect(5, -2, 12, 12)] = True
    # le bucher a droite
    appentis(p, 2, 11, -6, 5, 5, "w"); [p.box(-10, 1, b, -10, 2, b, po()) for b in (2, 6, 11)]; [p.set(a, y, b, ob("tas_bois", "west")) for a in (-6, -7, -8) for b in range(5, 11) for y in (1, 2) if ha(.85)]; USED[p.rect(-11, 1, -5, 12)] = True; p.box(-10, 0, 2, -6, 0, 11, "o:terre_automne")
    cheminee(p, 3, 7, 1, t+2, 2); q = Piece(p, -4, 1, 4, 10, 1, 5, [("e", 3)]); q.foyer("s", -1, 2, None); q.m("s", -1, "trophee_cerf", 4, 1, False); q.m("w", 3, "trophee_cerf", 3, 0, False); i_cuisine(q, "w"); M.fen("w", 3, 0) if 0 else None; q.suite("n", ["fauteuil", None, "caisse_fort"]); q.tapis(-2, 6, 2, 8); [p.box(-4, 6, b, 4, 6, b, po("x")) for b in (3, 7)]; lit_ = [(a, 2, 5) for a in ()]; piece(nom, p, 1, 2, 5, 3)
    p.set(-3, 1, -5, ob("billot_hache")); [p.set(a, 1, b, ob("peau_tendue", f)) for a, b, f in ((13, -4, "north"), (15, -4, "north"), (13, 3, "east"))]; borne_l(p, 4, -7); borne_l(p, -7, -6); [p.set(a, 1, -8, BAR) for a in (5, 6, 7, 8)]; p.set(13, 1, 8, ob("tas_bois")); p.set(12, 1, 9, ob("tonneau_fort")); [M.fen("s", -3, 0)]; M.fen("n", 0, 0, 1, 2, dy=6, volets=False, fleurs=False) if 0 else None
def mine(p, nom="mine"):
    """La mine d'or : un tertre de roche en gradins, le portail de bois, les rails, le chariot d'or, la grue a treuil, la cabane des mineurs."""
    Wx, D_ = 17, 24
    for a in range(-Wx, Wx+1):
        for b in range(0, D_+1):
            i, k = a//3, b//3; h = 9+min(b, 14)*.75-max(0, abs(a)-8)*2.-max(0, 3-b)*.9-max(0, b-20)*3.2+3*float(hsh(np.array(i+50), np.array(k+9), 71)); h = int(max(0, h if b > 1 or abs(a) > 5 else h))
            if h > 0:
                p.box(a, 0, b, a, h, b, "o:roc_gris"); ha(.55) and p.set(a, h, b, tire(["o:gazon_feuilles_roc", "o:mousse_roc", "o:roc_moussu", "o:gazon_or_roc"])); [p.set(a, y, b, "o:veine_or") for y in range(2, h) if ha(.05)]; x, z = p.at(a, b); H[I(x, z)] = max(H[I(x, z)], p.y)
    USED[p.rect(-Wx, -1, Wx, D_)] = True; sol_autour(p, -10, -14, 10, -1)
    # la galerie creusee : elle s'elargit en salle, puis deux boyaux
    p.box(-3, 1, 0, 3, 5, 12, "air"); p.box(-3, 0, 0, 3, 0, 12, "o:terre_automne"); p.box(-8, 1, 9, 8, 6, 19, "air"); p.box(-8, 0, 9, 8, 0, 19, "o:roc_sombre"); p.box(-9, 7, 8, 9, 8, 20, "o:roc_gris"); p.murs(-9, 0, 8, 9, 7, 20, "o:roc_gris"); p.box(-3, 1, 8, 3, 5, 8, "air"); [p.set(a, y, b, "o:veine_or") for a, y, b in ((-9, 2, 11), (-9, 3, 12), (-9, 2, 12), (-9, 4, 15), (9, 2, 13), (9, 3, 14), (9, 3, 13), (9, 5, 16), (-4, 3, 20), (-3, 3, 20), (-3, 4, 20), (5, 2, 20), (6, 2, 20), (6, 3, 20))]
    for b in (0, 4, 8, 12, 16): w = 3 if b < 9 else 3; [p.box(a, 1, b, a, 5 if b < 9 else 6, b, po("y", "miel")) for a in (-w, w)]; p.box(-w, 5 if b < 9 else 6, b, w, 5 if b < 9 else 6, b, po("x", "miel")); [p.set(a, 4, b, LAP) for a in ((-2, 2) if b == 0 else (0,))]
    p.box(-4, 6, -1, 4, 6, -1, po("x", "miel")); [p.box(a, 1, -1, a, 5, -1, po("y", "miel")) for a in (-4, 4)]; [p.set(a, 1, -1, PF) for a in (-5, 5)]; [p.set(a, 5, -1, esc("o:planches_miel", f, True)) for a, f in ((-3, "west"), (3, "east"))]; [p.set(a, 4, -1, LAP) for a in (-2, 2)]; [p.set(a, 5, -1, "chain[axis=y]") for a in (-2, 2)]; drap(p, -1, 7, -1, "north", "ban_marteau", 2, 3)
    [p.set(0, 1, b, "rail[shape=north_south]") for b in range(-12, 17)]; [p.set(a, 0, b, "o:planches_sombres") for a in (-1, 0, 1) for b in range(-12, 17, 2)]; p.set(0, 1, -5, ob("wagonnet_or")); p.set(0, 1, 15, ob("wagonnet_or")); [p.set(a, 1, b, ob(n)) for a, b, n in ((-7, 10, "caisse_fort"), (-7, 11, "tonneau_fort"), (7, 10, "ratelier_lances" if 0 else "caisse_fort"), (7, 18, "coffre_tresor"), (-7, 18, "tonneau_fort"), (6, 18, "lingots"))]; p.set(-6, 1, 18, "@chest"); p.box(5, 1, 12, 5, 1, 12, "o:etabli_fort[facing=north]")
    # les terrasses de bois : la cabane au-dessus du portail, la grue et son treuil a gauche
    y = 11; p.box(-7, y, 2, 15, y, 7, PM); [p.set(a, y+1, 2, "spruce_fence") for a in range(-7, 16)]; [p.box(a, 1, 2, a, y-1, 2, po()) for a in (8, 12, 15)]; p.box(-7, y+1, 3, 15, y+6, 7, "air"); C_ = Maison(p, -7, 4, -1, 9, y, (4,), sol=PM); C_.toit("x"); C_.porte("n", -4); C_.fen("n", -6, 0, 1, 2, fleurs=False); C_.fen("n", -2, 0, 1, 2, fleurs=False) if 0 else None; q = Piece(p, -6, 5, -2, 8, y, 4, [("n", -4)]); q.suite("s", ["lit_fort_tete" if 0 else "caisse_fort", "tonneau_fort", "etagere_haute", "coffre_tresor"]); q.suite("w", ["bureau_fort"]); p.set(-4, y+3, 6, LAP)
    grue(p, 12, 4, y+1, 6, "e", h=7); p.set(11, y+2, 5, ob("grande_roue", "north")) if 0 else (p.set(12, y+3, 3, ob("grande_roue", "north")), p.set(12, y+2, 5, ob("tonneau_couche")))
    # l'escalier de bois jusqu'aux terrasses, en deux volees
    [(p.set(16, 1+k, 14-k, esc("o:planches_miel", "north")), p.box(16, 2+k, 14-k, 16, 5+k, 14-k, "air")) for k in range(0)]
    for k in range(6): p.box(16, 1, -4+k, 17, k, -4+k, PS); [(p.set(a, 1+k, -4+k, esc(PM, "south")), p.box(a, 2+k, -4+k, a, 6+k, -4+k, "air")) for a in (16, 17)]
    p.box(16, 6, 2, 17, 6, 4, PM); p.box(16, 1, 2, 17, 5, 4, "o:roc_gris"); p.box(16, 7, 2, 17, 11, 4, "air")
    for k in range(5): [(p.set(a, 7+k, 4+k if 0 else 5+k, esc(PM, "south")), p.box(a, 8+k, 5+k, a, 12+k, 5+k, "air"), p.box(a, 1, 5+k, a, 6+k, 5+k, "o:roc_gris")) for a in (16, 17)]
    p.box(13, y, 7, 15, y, 11, PM); p.box(16, y, 10, 17, y, 11, PM); p.box(13, y+1, 7, 17, y+4, 11, "air"); [p.set(18, 7, b, "spruce_fence") for b in (2, 3, 4)]; [p.set(a, y+1, 12, "spruce_fence") for a in range(13, 18)]; p.box(12, y+1, 7, 12, y+3, 7, "air")
    # l'abri du bas
    A = p.sub(12, 0, -11); [A.box(a, 1, b, a, 3, b, po()) for a in (-3, 3) for b in (0, 4)]; croupe(A, -3, 0, 3, 4, 4); [A.set(a, 1, 4, ob(n)) for a, n in ((-2, "caisse_fort"), (-1, "tonneau_fort"), (0, "etabli_fort"), (1, "caisse_fort"), (2, "lingots"))]; [A.set(a, 1, 0, "spruce_fence") for a in (-2, -1, 2)]; A.set(0, 3, 2, LAP); USED[A.rect(-4, -1, 4, 5)] = True
    lampadaire(p, -6, -10); borne_l(p, 6, -13); [cageots(p, a, -3, 1, 2) for a in (-9, 7)]; piece(nom, p, 0, 1, 14, 3) if 0 else piece(nom, p, 3, 1, 14, 3); piece(nom+" cabane", p, -4, y+1, 6, 2); piece(nom+" terrasse", p, 5, y+1, 4, 3)
def ruine(p, nom="ruine"):
    """La porte du vieux chateau : herse a demi levee, lierre a fleurs jaunes, arcades brisees, tour au pavillon, canon."""
    sol_autour(p, -4, -14, 4, 20); R = lambda a, b: float(hsh(np.array(a+90), np.array(b+90), 77))
    def mur(a0, b0, a1, b1, h, casse=.35):
        for a in range(min(a0, a1), max(a0, a1)+1):
            for b in range(min(b0, b1), max(b0, b1)+1): t = h-int(casse*h*R((a+b)//2, 3)*2*abs(R((a-b)//3, 5)-.2)); t > 0 and p.box(a, 0, b, a, t, b, PF)
    mur(-16, 0, 16, 2, 9, .12); p.box(-4, 1, 0, 4, 6, 2, "air"); [p.set(a, 7-(abs(a) == 4)*1, b, PF) for a in range(-5, 6) for b in (-1, 3)]; [p.box(a, 0, b, a, 6, b, PF) for a in (-5, 5) for b in (-1, 3)]; [p.set(s*4, y, b, esc(PF, "east" if s > 0 else "west", True) if y == 5 else PF) for s in (-1, 1) for y in (5, 6) for b in (0, 1, 2)]; [p.set(s*3, 6, b, esc(PF, "east" if s > 0 else "west", True)) for s in (-1, 1) for b in (0, 1, 2)]
    [p.set(a, y, 1, "o:herse[facing=north]") for a in range(-3, 4) for y in (5, 6)]; [p.set(a, 4, 1, "o:herse_pointes[facing=north]") for a in range(-3, 4)]; [p.set(s*4, 3, -1 if 0 else 0, "o:herse[facing=north]") for s in ()]
    # la tour de droite, entiere ; celle de gauche, eventree
    p.box(-15, 0, 1, -8, 19, 8, PF); p.box(-14, 1, 2, -9, 18, 7, "air"); [p.set(a, 20, b, PF) for a in range(-16, -6, 2) for b in (0, 9)]; [p.set(a, 20, b, PF) for a in (-16, -7) for b in range(0, 10, 2)]; p.murs(-16, 19, 0, -7, 19, 9, PF); p.box(-14, 19, 2, -9, 19, 7, PF); t0 = tours_marches(p, -14, 2, -9, 7, 0, 19); [p.box(a, y, 1, a, y+2, 1, "air") for a, y in ((-12, 6), (-11, 13))]; p.box(-12, 1, 8, -11, 2, 8, "air"); mat(p, -9, 20, 1, 7); drap(p, -11, 13, 0, "north", "ban_rayee", 1, 3)
    for y in range(0, 17):
        for a in range(8, 16):
            for b in range(1, 9):
                if a in (8, 15) or b in (1, 8):
                    if y < 9+8*R(a//2, b//2) and not (a > 12 and b > 5 and y > 5): p.set(a, y, b, PF)
    [p.box(a, 10, 1, a+1, 13, 1, "air") for a in (11,)]; p.box(8, 1, 4, 8, 2, 5, "air"); p.box(9, 1, 2, 14, 1, 7, "air")
    # les arcades brisees derriere, la cour
    for k, a in enumerate((-4, 0, 4, 8)):
        p.box(a, 10, 1, a, 13+(k % 3), 1, PF); k < 3 and ha(.9) and [p.set(a+1, 14, 1, esc(PF, "west", True)), p.set(a+3, 14, 1, esc(PF, "east", True)), p.box(a+1, 15, 1, a+3, 15, 1, PF)] if k != 1 else None
    mur(-15, 9, -13, 22, 7, .5); mur(13, 9, 15, 22, 6, .6); mur(-12, 21, 12, 22, 5, .8); p.box(-3, 1, 20, 3, 6, 23, "air")
    for a, b, h in ((-7, 12, 3), (6, 13, 5), (-6, 17, 5), (7, 17, 2)): p.box(a, 1, b, a+1, h, b+1, PF); ha(.6) and p.set(a, h+1, b, dal(PF))
    for _ in range(26): a, b = int(RK.integers(-20, 21)), int(RK.integers(-12, -2)); abs(a) > 5 and p.get(a, 1, b) <= 1 and p.box(a, 1, b, a+int(RK.integers(0, 2)), int(RK.integers(1, 3)), b+int(RK.integers(0, 2)), PF)
    for a, h in ((6, 6), (7, 4), (9, 3), (10, 2), (-6, 5), (-7, 3), (-8, 2)): p.box(a, 0, -1, a, h, -1, PF); p.box(a, 0, -2, a, max(0, h-2), -2, PF)
    p.set(9, 1, -8, ob("canon", "north")); p.set(7, 1, -7, ob("boulets")); cageots(p, -8, -7, 1, 2); borne_l(p, 6, -5); [p.set(s*5, 4, -2, LAM+"[facing=north]") for s in (-1, 1)]; [drap(p, a, 6, -1, "north", "ban_rayee", 1, 3) for a in (7,)]; drap(p, -7, 5, -2, "north", "ban_petite", 1, 2) if 0 else None
    for _ in range(170):
        a, b = int(RK.integers(-16, 17)), tire([-1, -1, 3, 0]); y = int(RK.integers(4, 20))
        if p.get(a, y, b+1) == pid(PF) and p.get(a, y, b) <= 1 and b < 3: lierre(p, a, y, b, "north", int(RK.integers(2, 7)), ha(.45))
        elif p.get(a, y, 2) == pid(PF) and p.get(a, y, 3) <= 1: lierre(p, a, y, 3, "south", int(RK.integers(2, 6)), ha(.3))
    USED[p.rect(-18, -4, 18, 23)] = True; p.set(-10, 1, 4, "@chest"); piece(nom, p, 0, 1, 10, 4); piece(nom+" tour", p, -12, 20, 5, 3)
def tours_marches(p, a0, b0, a1, b1, y0, y1, m=None, depart=0):
    """Un escalier qui monte le long des quatre murs d'une piece carree ; debouche a y1."""
    m = m or DF; w, d = a1-a0, b1-b0; ring = [(a0+i, b0) for i in range(w)]+[(a1, b0+i) for i in range(d)]+[(a1-i, b1) for i in range(w)]+[(a0, b1-i) for i in range(d)]; F_ = ["east"]*w+["south"]*d+["west"]*w+["north"]*d; n = y1-y0; L = len(ring); k0 = (depart-n) % L if 0 else depart
    for k in range(n):
        a, b = ring[(k0+k) % L]; f = F_[(k0+k) % L]; p.set(a, y0+1+k, b, esc(m, f)); k and p.set(a, y0+k, b, esc(m, OPP[f], True))
        for j in range(2, 5): y0+k+j <= y1 and p.set(a, y0+k+j, b, "air")
    return (k0+n) % L
def arche_pont(p, a0, a1, y0, y1, b0, b1, m=PF):
    """Une grande arche surbaissee dans un tablier plein."""
    c = (a0+a1)/2; r = (a1-a0)/2+.5
    for a in range(a0, a1+1): h = int(round(y0+(y1-y0)*np.sqrt(max(0, 1-((a-c)/r)**2)))); h > y0 and p.box(a, y0, b0, a, h, b1, "air")
def pont_fort(p, nom="pont fort"):
    """Le pont habite : deux arches, une tour-porte au milieu, une tour a chaque bout, des galeries couvertes. Le crayon est au milieu du tablier ; le pont suit a."""
    yb = -13; L_ = 30; p.box(-L_, yb-4, -5, L_, 0, 5, PF); [arche_pont(p, a0, a1, yb-4, -3, -5, 5) for a0, a1 in ((-23, -5), (5, 23))]
    for a0, a1 in ((-23, -5), (5, 23)):   # l'eau repasse sous les arches
        for a in range(a0, a1+1):
            for b in range(-5, 6):
                x, z = p.at(a, b); i = I(x, z); H[i] = min(H[i], p.y+yb-1); V[i[0], i[1], H[i]+1:p.y-12+1] = np.where(V[i[0], i[1], H[i]+1:p.y-12+1] <= 1, 2, V[i[0], i[1], H[i]+1:p.y-12+1])
    q = p.rect(-L_-1, -8, L_+1, 8); USED[q] = True; p.box(-L_, 0, -5, L_, 0, 5, DF); p.box(-L_, 1, -5, L_, 12, 5, "air"); [p.set(a, 1, b, "spruce_fence") for a in range(-L_, L_+1) for b in (-5, 5)]; [p.set(a, 0, b, PF) for a in range(-L_, L_+1) for b in (-6, 6)]; [p.set(a, -1, b, esc(PF, "south" if b < 0 else "north", True)) for a in range(-L_, L_+1) for b in (-6, 6)]
    for a in range(-L_+4, L_, 6): [(p.set(a, 1, b, po()), p.set(a, 2, b, LAN)) for b in (-5, 5)]
    # les galeries couvertes : le passage au milieu, des chambres vers le nord
    for a0, a1 in ((-24, -6), (6, 24)):
        for a in range(a0, a1+1, 6): [p.box(a, 1, b, a, 4, b, po()) for b in (-3, 3)]
        [p.box(a0, 5, b, a1, 5, b, po("x")) for b in (-3, 3)]; [p.box(a, 5, -2, a, 5, 2, po("z")) for a in range(a0, a1+1, 6)]; m_ = (a0+a1)//2; toit(p, a0, -3, a1, 3, 6, "x", mur=PS, poinçon=False); [toit(p, u-2, -3, u+2, 0, 6, "z", jusqua=lambda v, h: v > -4+(h-6)+0 and h <= 6+(v+4) or v > 0, sans="1", poinçon=False) for u in (m_,)]; [toit(p, u-2, 0, u+2, 3, 6, "z", jusqua=lambda v, h: h <= 6+(4-v) or v < 0, sans="0", poinçon=False) for u in (m_,)]
        [p.set(a, 4, 0, LAP) for a in range(a0+3, a1, 6)]; [p.box(a, 1, 3, a, 3, 3, TC) for a in range(a0+1, a1) if (a-a0) % 6 and (a-a0)//6 in (0, 2)]; [p.set(a, 2, 3, FEN+"[facing=south]") for a in range(a0+1, a1) if (a-a0) % 6 in (2, 3, 4) and (a-a0)//6 in (0, 2)]; [p.set(a, 1, 2, ob(tire(["banc_fort", "caisse_fort", "tonneau_fort", "cageot_pommes", "banc_fort"]))) for a in range(a0+1, a1) if (a-a0)//6 in (0, 2) and (a-a0) % 6 in (1, 2, 4, 5)]; [p.set(a, 2, -4 if 0 else -3, "o:jardiniere_automne[facing=north]") for a in ()]
        [drap(p, a, -5, -7 if 0 else -6, "north", "ban_rayee", 1, 3) for a in ()]; [drap(p, a, -4, s*7, "north" if s < 0 else "south", "ban_rayee", 1, 3) for a in (a0, a1) for s in (-1, 1)]
    # la tour-porte du milieu
    M = Maison(p, -5, -6, 5, 6, 0, (6, 5), sol=DF, pierre=1); p.box(-5, 1, -2, 5, 4, 2, "air"); [p.set(a, 4, b, esc(PF, f, True)) for a in (-5, 5) for b, f in ((-2, "north"), (2, "south"))]; p.box(-4, 1, -5, 4, 5, 5, "air"); p.box(-4, 6, -5, 4, 6, 5, PM); M.toit("z"); drap(p, -1, 7, -7, "north", "ban_roue", 2, 4); drap(p, 0, 7, 7, "south", "ban_roue", 2, 4) if 0 else drap(p, -1, 7, 7, "south", "ban_roue", 2, 4); [M.fen(c, u, 1, 1, 2, volets=False) for c in "ns" for u in (-3, 3)]; mat(p, 0, M.faite+1, 0, 6)
    [p.box(a, yb-4, b, a, -1, b, PF) for a in range(-4, 5) for b in (-6, -7, 6, 7)]; [p.box(a, yb-4, b, a, -7, b, PF) for a in range(-2, 3) for b in (-8, 8)]; [M.lampe(c, u, 3) for c in "ew" for u in (-3, 3)]
    p.box(3, 1, 3, 3, 6, 3, "ladder[facing=north]") if 0 else [p.set(4, y, 4, "ladder[facing=west]") for y in range(1, 7)]; q = Piece(p, -4, -5, 4, 5, 6, 5, [], [(4, 4), (3, 4)]); i_caserne(q, "w", "n"); q.suite("e", ["bureau_fort", "caisse_fort", "coffre_tresor"]); q.p.set(0, 5, 0, LAP); piece(nom, p, 0, 1, 0, 2)
    # les deux tours des bouts
    for s in (-1, 1): tour_pierre(p, s*30, 9 if 0 else s*0-9, yb+6, 8, 3, "s", None, True); p.box(s*30-1, 0, -7, s*30+1, 0, -5, DF); p.box(s*30, 1, -6, s*30, 2, -6, "dark_oak_door[facing=north,half=lower,hinge=left]") if 0 else p.box(s*30, 1, -6, s*30, 2, -6, "air")
def quai(p, a0, b0, a1, b1, m="o:planches_miel", pas=5, y=0, fond=8, barr=None, lampes=True):
    """Un ponton sur pilotis de pierre et de bois ; barr : les cotes a barriere."""
    p.box(a0, y, b0, a1, y, b1, m); p.box(a0, y, b0, a1, y, b0, po("x")); p.box(a0, y, b1, a1, y, b1, po("x")); USED[p.rect(a0, b0, a1, b1)] = True; k = 0
    for a in sorted(set(range(a0, a1+1, pas)) | {a1}):
        for b in sorted(set(range(b0, b1+1, pas)) | {b1}):
            if a in (a0, a1) or b in (b0, b1):
                p.box(a, y-fond, b, a, y-1, b, po()); p.set(a, y, b, po()); p.set(a, y-2, b, PF) if 0 else None; k += 1
                if p.get(a, y+1, b) <= 1: p.set(a, y+1, b, ob("pieu_corde")); lampes and k % 2 == 0 and p.set(a, y+2, b, LAN)
def chantier(p, nom="chantier"):
    """Le chantier naval : la grande nef ouverte et sa coque en construction, la maison du maitre, l'auvent et la meule."""
    sol_autour(p, -19, -8, 19, 16); M = Maison(p, -14, 0, 4, 16, 0, (9,), sol="o:pave_automne", mur=PS); t = M.toit("z", mur=PS); M.ouvre("n", -12, 2, 1, 8); [p.box(a, 1, b, a, 9, b, po("y", "miel")) for a in (-13, 3) for b in (0,)]; p.box(-13, 9, 0, 3, 9, 0, po("x", "miel")); [p.set(a, 9-i, 0, po("x", "miel")) for s, x in ((1, -12), (-1, 2)) for i in (1, 2, 3) for a in (x+s*(3-i),)]; p.set(-5, 14, -1, ob("grande_roue")); [drap(p, a, 5, -1, "north", "ban_rayee", 1, 3) for a in (-14, 4)]; mat(p, -5, t+1, 0, 6)
    # la coque sur ses tins
    def coque(c, b0, b1, y, mi):
        for b in range(b0, b1+1):
            f = (b-b0)/(b1-b0); w = 3 if .22 < f < .8 else 2 if .1 < f < .92 else 1; up = 1 if f < .15 or f > .9 else 0
            for j in range(0, 5):
                ww = max(0, w-(2 if j == 0 else 1 if j == 1 else 0)); 
                for i in {-ww, ww} if j else range(-ww, ww+1): p.set(c+i, y+j+up, b, PM)
                if j == 1: p.box(c-ww, y+j+up, b, c+ww, y+j+up, b, PM)
            p.box(c-w+1, y+4, b, c+w-1, y+4, b, "air") if w > 1 else None; b % 3 == 0 and [p.set(c+i, y+5+up, b, "spruce_fence") for i in {-w, w}]
        p.box(c, y, b0-1, c, y+6, b0-1, po("y", "miel")); [p.set(c, y-1, b, po("z", "miel")) for b in range(b0, b1+1)]
    coque(-5, 3, 14, 2, 0); [p.box(a, 1, b, a, 3 if abs(a+5) > 2 else 1, b, po("y", "miel")) for a in (-9, -8, -2, -1) for b in (6, 11) if 0]; [p.box(a, 1, b, a, 2, b, po("y", "miel")) for a in (-9, -1) for b in (5, 9, 13)]
    # la coursive, les outils, la poulie
    p.box(-13, 5, 13, 3, 5, 15, PM) if 0 else [p.box(a0, 5, 1, a1, 5, 15, PM) for a0, a1 in ((-13, -12),)]; [p.set(-11, 6, b, "spruce_fence") if 0 else p.set(-12, 6, b, "spruce_fence") for b in range(1, 13)]; [p.set(-13, y, 15, "ladder[facing=north]") for y in range(1, 6)]; p.set(-13, 5, 14, PM); p.set(-12, 6, 14, "air"); [p.set(-13, 6, b, ob(n, "east")) for b, n in ((2, "caisse_fort"), (3, "caisse_fort"), (5, "cordage"), (8, "tonneau_fort"), (9, "rondins"))]
    [p.box(-14, 9, b, 4, 9, b, po("x")) for b in (4, 8, 12)]; p.box(-5, 9, 8, -5, 9, 8, po("x")); p.set(-5, 8, 8, ob("poulie")); [p.set(-5, y, 8, "o:grosse_chaine[facing=north]") for y in (7,)]; [p.set(a, 8, b, LAP) for a in (-10, 0) for b in (4, 12)]; q = Piece(p, -13, 1, 3, 15, 0, 9, [("n", -5), ("n", -9), ("n", 0)], [(a, b) for a in range(-10, 1) for b in range(1, 16)]+[(-13, 15), (-13, 14)]); q.suite("w", ["etabli_fort", None, "caisse_fort", "rondins", "tonneau_fort", None, "ratelier_lances" if 0 else "caisse_fort"]); q.suite("e", ["planches_pile", "planches_pile", "rondins", "rondins", None, "etabli_fort", "tonneau_fort", "caisse_fort", "sacs_farine"]); [q.m("e", u, n, 3, 0, False) for u, n in ((3, "filet_corde"), (4, "filet_corde"), (8, "ratelier_outils"), (10, "ratelier_outils"), (12, "rouleau_corde"))]; q.m("w", 3, "filet_corde", 3, 0, False); p.box(-7, 1, 15, -3, 1, 15, ob("planches_pile")) if 0 else None; piece(nom, p, 1, 1, 8, 3)
    # la maison du maitre de hache
    A = Maison(p, 4, 3, 14, 13, 0, (5, 4), pierre=1); A.toit("x", sans="0"); A.porte("n", 9); A.fen("n", 6, 1); A.fen("n", 11, 1); A.fen("n", 11, 0, 2, 2, fleurs=False); A.fen("e", 6, 0); A.fen("e", 6, 1); cheminee(p, 5, 11, 5, A.faite+5, 2); auvent(p, 8, 18, 4, 2 if 0 else -3, 3, -1, True) if 0 else None; appentis(p, 3, 12, 15, 5, 4, "e", RU) if 0 else auvent(p, 3, 12, 4, 15, 5, 1, True, 0, "z"); [p.set(17, 1, b, ob("meule_grande", "east")) for b in (5,)]; tablee(p, 17, 9, 1); p.set(16, 1, 12, ob("caisse_fort")); q = Piece(p, 5, 4, 13, 12, 0, 5, [("n", 9)], [(a, b) for a in range(5, 11) for b in (11, 12)]); A.escalier(6, 12, "e", 0); i_carto(q, "w"); q = Piece(p, 5, 4, 13, 12, 5, 4, [], [(a, b) for a in range(5, 13) for b in (11, 12)]); i_chambre(q, "w"); [p.set(a, 6, 11, BAR) for a in range(7, 11)]; piece(nom+" maison", p, 9, 1, 6, 3); piece(nom+" etage", p, 10, 6, 8, 4)
    cageots(p, 5, 1, 1, 3); lampadaire(p, 17, -6); borne_l(p, -17, -6)
def entrepot(p, nom="entrepot"):
    """L'entrepot du port : le grand porche sur le quai, la tour de guet, la grue a treuil, l'auvent raye."""
    M = Maison(p, -8, 0, 8, 12, 0, (6,), sol="o:pave_automne"); M.toit("x"); M.aile("n", -5, 5, 0); M.ouvre("n", -4, 4, 1, 5); [p.box(a, 1, 0, a, 5, 0, po("y", "miel")) for a in (-4, 4)]; [p.set(a, 5, 0, esc(PS, f, True)) for a, f in ((-3, "west"), (3, "east"))]; [p.set(a, 1, -1, PF) for a in (-5, 5)]; [p.set(a, 2, -1, LAN) for a in (-5, 5)]
    for s, a in ((-1, -7), (1, 6)): drap(p, a, 1, -1, "north", "grange", 2, 3) if 0 else None
    drap(p, 6, 1, -1, "north", "grange", 2, 3); drap(p, -7, 1, -1, "north", "grange", 2, 3); q = Piece(p, -7, 1, 7, 11, 0, 6, [("n", 0), ("n", -2), ("n", 2)]); i_entrepot(q); p.set(4, 5, 5, ob("caisse_suspendue")); [q.m(c, 5, "filet_corde", 3, 0, False) for c in "ew"]; piece(nom, p, 0, 1, 5, 3); [M.fen("s", u, 0) for u in (-5, 3)]
    tour_pierre(p, -13, 4, 0, 10, 3, "n", nom+" tour"); drap(p, -14, 5, 0, "north", "ban_roue", 2, 4); p.box(-10, 1, 3, -9, 6, 8, PF) if 0 else None
    p.box(10, 1, 1, 14, 9, 5, "air"); [p.box(a, 1, b, a, 5, b, po()) for a in (11, 15) for b in (2, 6)]; p.box(10, 6, 1, 16, 6, 7, PM); p.murs(10, 6, 1, 16, 6, 7, po("x")); p.box(12, 7, 3, 14, 7, 5, PS); grue(p, 13, 4, 7, 6, "n", h=7); p.set(12, 9, 4, ob("grande_roue", "east")) if 0 else p.set(14, 9, 4, ob("roue_charrette", "east")); auvent(p, 10, 16, 5, 1, 3, -1, True); [p.set(a, 1, 1, ob(n)) for a, n in ((12, "sacs_farine"), (13, "caisse_fort"), (14, "tonneau_fort"))]; [p.set(a, 1, 4, ob("rondins")) for a in (12, 13, 14)]; USED[p.rect(-17, -1, 17, 13)] = True
def phare(p, nom="phare"):
    """Le phare sur son rocher : la tour qui s'affine, la galerie, la grande lanterne d'or, la maison du gardien."""
    M = Maison(p, -14, -2, -4, 7, 0, (5,)); M.toit("x"); M.aile("n", -12, -7); M.fen("n", -11, 0, 3, 2); M.fen("n", -7, 0, 1, 2) if 0 else None; M.porte("n", -6); cheminee(p, -13, 5, 5, M.faite+2, 2); [M.fen("w", b, 0) for b in (1,)]; q = Piece(p, -13, -1, -5, 6, 0, 5, [("n", -6), ("e", 3)]); i_logis(q, "s", None); q.p.box(-4, 1, 3, -4, 2, 3, "air"); lits = q.libre(-12, 0) and None; piece(nom+" maison", p, -7, 1, 1, 3)
    R = [(0, 10, 5), (11, 20, 4)]; c, d = 3, 3
    for y0, y1, r in R:
        for x in range(-r, r+1):
            for z in range(-r, r+1):
                k = x*x+z*z
                if k <= (r+.4)**2: p.box(c+x, y0, d+z, c+x, y1, d+z, "air" if k <= (r-.6)**2 and max(abs(x), abs(z)) <= 2 else (PF if y0 == 0 and 0 or y0 == 0 else TC)); 
        p.murs(c-2, y0, d-2, c+2, y1, d+2, "air")
    for x, z in ((-5, 0), (5, 0), (0, -5), (0, 5)): p.box(c+x, 1, d+z, c+x, 10, d+z, PF)
    for x in range(-5, 6):
        for z in range(-5, 6):
            k = x*x+z*z
            if k <= 5.4**2 and k > 4.4**2: p.box(c+x, 5, d+z, c+x, 10, d+z, TC); p.set(c+x, 10, d+z, po("x")); p.set(c+x, 11, d+z, dal(PF))
    p.box(c-2, 0, d-2, c+2, 0, d+2, DF); y2 = 21; r = 6
    for x in range(-r, r+1):
        for z in range(-r, r+1):
            k = np.hypot(x, z)
            if k <= r+.3:
                p.set(c+x, y2, d+z, PM if k < r-.7 else PS); p.box(c+x, y2+1, d+z, c+x, y2+7, d+z, "air"); k > r-.7 and p.set(c+x, y2+1, d+z, "spruce_fence"); 4.4 < k <= 5.4 and p.set(c+x, y2-1, d+z, dal(PS, True))
    tours_marches(p, c-2, d-2, c+2, d+2, 0, y2, DF, 9); [p.set(c, y, d, "chain[axis=y]") for y in (17, 18)]; p.set(c, 16, d, LAP); p.set(c, 9, d, LAP)
    p.box(c-1, y2+0, d-1, c+1, y2+0, d+1, PM) if 0 else None; p.set(c, y2+2, d, ob("grande_lanterne")); [p.set(c+i, y2+1, d+k, PF) for i in (-1, 0, 1) for k in (-1, 0, 1)]; [p.set(c+i, y2, d+k, PF) for i in (-1, 0, 1) for k in (-1, 0, 1)]; [p.set(c+i, y2+j, d+k, "barrier") for i in (-1, 0, 1) for k in (-1, 0, 1) for j in (2, 3) if (i, k, j) != (0, 0, 2)]
    for x, z in ((-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3), (3, -3), (-3, 3), (3, 3)): p.box(c+x, y2+1, d+z, c+x, y2+4, d+z, po())
    p.murs(c-4, y2+5, d-4, c+4, y2+5, d+4, po("x")); t = croupe(p, c-4, d-4, c+4, d+4, y2+6, ov=1); mat(p, c, t, d, 5, False); p.set(c+4, y2+1, d-2, ob("longue_vue_or", "north")); p.set(c-4, y2+1, d+2, ob("caisse_fort"))
    a, b = c, d-5; p.box(a, 1, b, a, 2, d-3, "air"); p.set(a, 1, b, "dark_oak_door[facing=south,half=lower,hinge=left]"); p.set(a, 2, b, "dark_oak_door[facing=south,half=upper,hinge=left]"); p.set(a, 3, b, po("x")); [p.set(a+s, 3, b-1, LAM+"[facing=north]") for s in (-1, 1)]; [p.set(c+x, y, d+z, FEN+f"[facing={f}]") for y in (7, 8) for x, z, f in ((-5, 0, "west"), (5, 0, "east"), (0, 5, "south"))]; [p.box(c+x, 7, d+z, c+x, 8, d+z, "air") for x, z in ((-4, 0), (4, 0), (0, 4), (-3, 0), (3, 0), (0, 3))]; [p.set(c+x, y, d+z, FEN+f"[facing={f}]") for y in (14, 15) for x, z, f in ((-4, 0, "west"), (4, 0, "east"), (0, 4, "south"), (0, -4, "north"))]; [p.box(c+x, 14, d+z, c+x, 15, d+z, "air") for x, z in ((-3, 0), (3, 0), (0, 3), (0, -3))]
    drap(p, c-1, 14 if 0 else 12, d-5, "north", "ban_roue", 2, 4) if 0 else [drap(p, c+x, 12, d+z, f, "ban_rayee", 1, 3) for x, z, f in ((-2, -5 if 0 else -4-1+0, "north"), (2, -5, "north"), (5, -2, "east"), (5, 2, "east"))]
    USED[p.rect(-15, -4, 10, 10)] = True; tablee(p, -11, -5, 2); [borne_l(p, a, b) for a, b in ((-15, -6), (-3, -6), (6, -5))]; piece(nom, p, c, 1, d, 1) if 0 else piece(nom, p, c-4, y2+1, d, 2)
def capitaine(p, nom="capitaine"):
    """Le fort du capitaine : terrasse de pierre aux arcades, grand escalier, manoir a colombages et sa banniere au crane, deux tours, canon et sphere."""
    y = 7; p.box(-20, 0, 6, 20, y, 26, PF); p.box(-20, y+1, 6, 20, y+14, 26, "air"); p.box(-20, y, 6, 20, y, 26, DF); USED[p.rect(-24, -9, 24, 27)] = True; sol_autour(p, -22, -9, 22, 5); p.box(-4, 1, 1, 4, y, 5, PF); [p.box(-3, 1+k, -2+k, 3, 1+k, -2+k, esc(PF, "south")) if 0 else None for k in range(7)]
    degres(p, -3, 3, y, 5, 1, PF); p.box(-3, y, 6, 3, y, 6, DF); [p.box(a, 1, b, a, max(1, min(y+1, y+1-(5-b))), b, PF) for a in (-4, 4) for b in range(-1, 6)]; [p.set(a, y+1, b, "dark_oak_fence") for a in list(range(-20, -4))+list(range(5, 21)) for b in (6,)]; [(p.set(a, y+1, 6, PF), p.set(a, y+2, 6, LAN)) for a in (-4, 4, -12, 12)]; p.box(-3, y+1, 6, 3, y+1, 6, "air")
    # sous la terrasse : des caves voutees
    for s in (-1, 1):
        for a0 in (6, 13):
            x0, x1 = sorted((s*a0, s*(a0+4))); p.box(x0, 1, 6, x1, 4, 13, "air"); p.box(x0, 0, 6, x1, 0, 13, "o:pave_automne"); p.set(x0, 4, 6, esc(PF, "west", True)); p.set(x1, 4, 6, esc(PF, "east", True)); [p.set(x, 1, 12, ob(tire(["tonneau_couche", "tonneau_fort", "caisse_fort"]))) for x in range(x0, x1+1)]; [p.set(x, 2, 12, ob(tire(["tonneau_couche", "caisse_fort"]))) for x in range(x0, x1+1) if ha(.6)]; p.set((x0+x1)//2, 4, 9, LAP); [p.set(x, 1, 13, PF) for x in range(x0, x1+1)]
    # le manoir
    Q = p.sub(0, y, 10); M = Maison(Q, -13, 0, 13, 13, 0, (5, 5)); M.toit("x"); t = M.aile("n", -5, 5); M.porte("n", 0, double=True); drap(Q, -1, 7, -1, "north", "ban_crane", 2, 3); [M.fen("n", u, 0) for u in (-11, -7, 6, 10)]; [M.fen("n", u, 1) for u in (-10, 9, -4, 3)]; [M.ban("n", u, 2, "ban_rayee") for u in (-3, 4)]; mat(Q, 0, t+1, 0, 6); cheminee(Q, 11, 9, 10, M.faite+2, 2)
    q = Piece(Q, -12, 1, 12, 12, 0, 5, [("n", 0), ("n", 1)], [(a, b) for a in range(5, 13) for b in (11, 12)]); M.escalier(6, 12, "e", 0); grande_table(Q, -2, 6, 2); q.pris |= {(a, b) for a in range(-4, 4) for b in (4, 5, 6, 7)}; q.foyer("s", -2, 3, "bouclier_roue"); q.suite("w", ["etagere_livres_fort", "globe_fort", "coffre_tresor", None, "armure", "ratelier_lances", "etagere_livres_fort"]); q.suite("e", ["bureau_fort", "rouleaux_cartes", None, "etagere_livres_fort", "commode"]); q.ban("s", -7, "ban_epees", 2, 3, 2); q.poutres(5); q = Piece(Q, -12, 1, 12, 12, 5, 5, [], [(a, b) for a in range(5, 13) for b in (11, 12)]); [Q.set(a, 6, 11, BAR) for a in range(7, 11)]; Q.box(-3, 6, 1, -3, 9, 12, TC); Q.box(-3, 6, 6, -3, 7, 6, "air"); i_chambre(Piece(Q, -12, 1, -4, 12, 5, 5, [("e", 6)]), "w"); q2 = Piece(Q, -2, 1, 12, 12, 5, 5, [("w", 6)], [(a, b) for a in range(4, 13) for b in (11, 12)]); i_carto(q2, "e"); [M.fen(c, b, e) for c in "ew" for b in (3, 8) for e in (0, 1)]; [M.fen("s", u, e) for u in (-9,) for e in (0, 1)]
    piece(nom, Q, 0, 1, 3, 2); piece(nom+" etage", Q, 4, 6, 8, 4); piece(nom+" chambre", Q, -6, 6, 6, 3)
    for s in (-1, 1): tour_pierre(p, s*20, 6, 0, 15, 3, "n", nom+f" tour {s}"); drap(p, s*20, 9, 2, "north", "ban_rayee", 1, 3); p.box(s*20-1, y, 10, s*20+1, y, 10, DF)
    p.set(12, 1, -4, ob("canon")); p.set(9, 1, -4, ob("boulets")); p.set(-9, 1, -3, "o:table_fort[facing=north]"); p.set(-9, 2, -3, ob("sphere_armillaire")); [borne_l(p, a, -8) for a in (-8, 8)]; cageots(p, -14, -6, 1, 3); cageots(p, 15, -7, 1, 2)
def taverne_port(p, nom="taverne du port"):
    """La taverne au tonneau geant : galerie tout autour, auvents rayes, tables, banniere a la roue sous le grand pignon."""
    sol_autour(p, -13, -9, 13, 12); M = Maison(p, -9, 0, 9, 10, 1, (5, 5)); M.toit("z") if 0 else M.toit("x"); t = M.aile("n", -6, 6); drap(p, -1, 9 if 0 else 8, -1, "north", "ban_roue", 2, 4); mat(p, 0, t+1, 0, 5); M.balcon("n", -11, 11, 1, 3, porte=-5); [M.fen("n", u, 1) for u in (-8, 3, 7)]; [M.fen("n", u, 0, 2, 2, fleurs=False) for u in (-8, 3)] ; M.porte("n", -2); degres(p, -4, 0, 1, -1)
    p.box(6, 1, -1, 10, 1, -1, PF); p.set(8, 3, 0, "air"); p.box(7, 1, 0, 9, 4, 0, PS); p.set(8, 3, -1, ob("tonneau_geant")) if 0 else (p.box(6, 1, 0, 9, 5, 2, "air"), p.box(6, 1, 3, 9, 5, 3, PS), p.box(6, 1, 0, 9, 1, 2, PF), p.box(6, 1, 0, 6, 5, 2, PS), p.set(8, 3, 0, ob("tonneau_geant")), p.box(6, 6, 0, 9, 6, 2, PM))
    auvent(p, -11, -5, 5, -4, 3, -1, True, 0); auvent(p, 0, 5, 5, -4, 3, -1, True, 0); [tablee(p, a, b, 2) for a, b in ((-9, -6), (2, -6), (8, -7))]; cageots(p, 11, -2, 1, 3, (0, 1)); [M.fen(c, b, e) for c in "ew" for b in (4, 7) for e in (0, 1)]; [M.fen("s", u, e) for u in (-7, -3) for e in (0, 1)]; cheminee(p, 6, 8, 11, M.faite+3, 2)
    q = Piece(p, -8, 1, 8, 9, 1, 5, [("n", -2)], [(a, b) for a in range(0, 9) for b in (8, 9)]+[(a, b) for a in range(5, 9) for b in range(1, 5)]); M.escalier(1, 9, "e", 0); i_taverne(q, "w", "s" if 0 else "e") if 0 else (q.suite("n", ["banc_fort"]), i_taverne(q, "w", "w") if 0 else None); u0, u1 = 1, 9
    for u in range(1, 10): q.m("w", u, tire(["etagere_bouteilles", "tonneau_couche", "tonneau_fort"])); q.m("w", u, "etagere_bouteilles", 2, 0, False); u < 8 and q.m("w", u, "comptoir_fort", 1, 2); u % 2 == 0 and q.m("w", u, "tabouret_rouge", 1, 3)
    [(p.set(a, 2, b, ob("table_chemin")), p.set(a, 3, b, ob(tire(["repas", "chopes_biere"]))), [p.set(a, 2, b+k, ob("tabouret_fort")) for k in (-1, 1)]) for a, b in ((-2, 5), (1, 5), (3, 5))]; q.poutres(); q = Piece(p, -8, 1, 8, 9, 6, 5, [("n", -5)], [(a, b) for a in range(0, 9) for b in (8, 9)]); [p.set(a, 7, 8, BAR) for a in range(2, 6)]; p.box(-1, 7, 1, -1, 10, 9, TC); p.box(-1, 7, 4, -1, 8, 4, "air"); i_chambre(Piece(p, 0, 1, 8, 7, 6, 5, [("w", 4)]), "e"); i_chambre(Piece(p, -8, 1, -2, 9, 6, 5, [("n", -5), ("e", 4)]), "w"); piece(nom, p, -1, 2, 3, 2); piece(nom+" etage", p, 3, 7, 6, 3)
def moulin(p, nom="moulin a vent"):
    """Le moulin a vent : la tour a pans de bois qui s'affine, ses ailes de toile rouge et blanche, la terrasse de pierre, la maison du meunier."""
    y = 3; p.box(-13, 0, 0, 13, y, 16, PF); p.box(-13, y, 0, 13, y, 16, "o:pave_feuilles"); p.box(-13, y+1, 0, 13, y+24, 16, "air"); p.murs(-13, y, 0, 13, y, 16, PF); USED[p.rect(-14, -8, 14, 17)] = True; sol_autour(p, -10, -8, 6, -1)
    [p.set(a, y+1, 0, "spruce_fence") for a in range(-13, 14) if not -5 <= a <= -3]; [p.set(s*13, y+1, b, "spruce_fence") for s in (-1, 1) for b in range(1, 17)]; [p.set(a, y+1, 16, "spruce_fence") for a in range(-13, 14)]; degres(p, -5, -3, y, -1); [(p.set(a, y+1, 0, PF), p.set(a, y+2, 0, LAN)) for a in (-6, -2)]; p.box(-5, y+1, 0, -3, y+3, 0, "air")
    c, d = -5, 8   # la tour, a droite
    for k in range(0, 15):
        r = 4 if k < 6 else 3
        for x in range(-r, r+1):
            for z in range(-r, r+1):
                if abs(x)+abs(z) > r*2-1+(0): continue
                m = max(abs(x), abs(z)) == r or abs(x)+abs(z) == r*2-1; coin = abs(x)+abs(z) >= r*2-1; p.set(c+x, y+k, d+z, (po() if coin else TC if k > 1 else PF) if m else ("air" if k else DF))
    for z in range(-4, 5):
        for x in range(-4, 5):
            if abs(x)+abs(z) <= 7: max(abs(x), abs(z)) < 4 and p.set(c+x, y+6, d+z, PM); (max(abs(x), abs(z)) == 4 or abs(x)+abs(z) == 7) and p.set(c+x, y+6, d+z, po("x"))
    [p.set(c+x, y+11, d+z, PM) for x in range(-2, 3) for z in range(-2, 3)]; p.murs(c-3, y+15, d-3, c+3, y+15, d+3, po("x")); t = croupe(p, c-3, d-3, c+3, d+3, y+16, ov=1); mat(p, c, t, d, 4, False)
    [p.set(c+x, y+5, d+z, dal(TO)) for x in range(-5, 6) for z in range(-5, 6) if (max(abs(x), abs(z)) == 5 or abs(x)+abs(z) == 8) and abs(x)+abs(z) < 9 and 0]; p.set(c, y+13, d-3, po("z")); p.set(c, y+13, d-4, "o:moyeu_voiles[facing=north]"); [p.set(c+x, y+k, d+z, FEN+f"[facing={f}]") for k in (3, 4) for x, z, f in ((4, 0, "east"), (-4, 0, "west"), (0, 4, "south"))]; [p.set(c+x, y+k, d+z, FEN+f"[facing={f}]") for k in (8, 9) for x, z, f in ((3, 0, "east"), (-3, 0, "west"), (0, 3, "south"), (0, -3, "north"))]
    p.set(c, y+1, d-4, "dark_oak_door[facing=south,half=lower,hinge=left]"); p.set(c, y+2, d-4, "dark_oak_door[facing=south,half=upper,hinge=left]"); p.set(c, y+3, d-4, po("x")); [p.set(c+s, y+3, d-5, LAM+"[facing=north]") for s in (-1, 1)]; [p.set(c+2, k, d+2, "ladder[facing=north]") for k in range(y+1, y+12)]; [p.set(c+2, k, d+3, PS) for k in range(y+1, y+12)]
    p.box(c-1, y+1, d-1 if 0 else d, c, y+1, d+1, PF); [p.set(c+x, y+2, d+z, dal(PF)) for x in (-1, 0) for z in (0, 1)]; p.box(c, y+7, d, c, y+12, d, po()); [p.set(c+x, y+1, d+z, ob(n)) for x, z, n in ((-3, 0, "sacs_farine"), (-3, 1, "sacs_farine"), (-2, 2, "panier_ble"), (3, 0, "tonneau_fort"), (3, -1, "panier_ble"))]; [p.set(c+x, y+7, d+z, ob(n)) for x, z, n in ((-2, -1, "sacs_farine"), (-2, 0, "sacs_farine"), (-2, 1, "caisse_fort"))]; p.set(c, y+5, d-1, LAP); p.set(c-1, y+10, d-1, LAP)
    Q = p.sub(7, y, 5); M = Maison(Q, -5, 0, 5, 8, 0, (5,)); M.toit("x"); M.porte("n", 0) if 0 else M.porte("n", 2); M.fen("n", -3, 0, 2, 2, fleurs=False); auvent(Q, -4, 0, 4, -1, 2, -1, True); cheminee(Q, 3, 5, 5, M.faite+2, 2); q = Piece(Q, -4, 1, 4, 7, 0, 5, [("n", 2)]); i_boulanger(q, "s") if 0 else i_logis(q, "w", None); M.fen("e", 3, 0); M.fen("s", -2, 0); drap(p, 8, 1, -1, "north", "ban_petite", 1, 2); [p.set(a, y+1, 2, ob(n)) for a, n in ((12, "sacs_farine"), (11, "sacs_farine"), (1, "tonneau_fort"))]
    piece(nom, p, c, y+1, d-2, 2); piece(nom+" haut", p, c, y+12, d-1, 2); piece(nom+" maison", Q, 0, 1, 3, 3); [lierre(p, a, y, -1, "north", 3, ha(.5)) for a in (-12, -9, 1, 4, 11)]
def champ(p, a0, b0, a1, b1, sorte, y=0, cloture=True):
    """Une planche de culture : ble, citrouilles, choux, tomates, bordee de bois."""
    USED[p.rect(a0-1, b0-1, a1+1, b1+1)] = True; age = {"wheat": 7, "carrots": 7, "potatoes": 7, "beetroots": 3}
    for a in range(a0, a1+1):
        for b in range(b0, b1+1):
            if sorte == "citrouille": p.set(a, y, b, "o:terre_automne"); r = RK.random(); p.set(a, y+1, b, "pumpkin" if r < .30 else "o:touffe_olive_basse" if r < .75 else "air")
            elif sorte == "choux": p.set(a, y, b, "o:terre_automne"); (a+b) % 2 == 0 and p.set(a, y+1, b, "melon" if ha(.5) else "o:touffe_olive_basse")
            elif sorte == "tomates": p.set(a, y, b, "o:terre_automne"); p.set(a, y+1, b, "o:tomates" if a % 2 == 0 else "air")
            else: p.set(a, y, b, "farmland[moisture=7]"); p.set(a, y+1, b, f"{sorte}[age={age[sorte]}]")
    if (a1-a0) > 6 and sorte in age: [p.set((a0+a1)//2, y, b, "water") for b in range(b0, b1+1)]; [p.set((a0+a1)//2, y+1, b, "air") for b in range(b0, b1+1)]
    if cloture:
        for a in range(a0-1, a1+2): p.set(a, y+1, b0-1, "spruce_fence") if abs(a-(a0+a1)//2) > 0 else p.set(a, y+1, b0-1, "spruce_fence_gate[facing=north]"); p.set(a, y+1, b1+1, "spruce_fence") if p.get(a, y+1, b1+1) <= 1 else None
        for b in range(b0, b1+1): [p.set(a, y+1, b, "spruce_fence") for a in (a0-1, a1+1) if p.get(a, y+1, b) <= 1]
def ferme(p, nom="ferme"):
    """La ferme en terrasses : le corps de logis et la grange rouge en haut, un grand escalier de pierre, les bles et les potagers en gradins."""
    def terrasse(b0, b1, y, a0=-26, a1=26): p.box(a0, 0, b0, a1, y-1, b1, "o:terre_automne"); p.box(a0, 0, b0, a1, y, b0, PF); [p.box(a, 0, b0, a, y, b1, PF) for a in (a0, a1)]; p.box(a0+1, y, b0+1, a1-1, y, b1, "o:herbe_feuilles"); p.box(a0, y+1, b0, a1, y+16, b1, "air"); USED[p.rect(a0, b0-1, a1, b1)] = True
    terrasse(4, 38, 2); terrasse(15, 38, 4); terrasse(26, 38, 6); solide(p, -25, -9, 25, 3)
    for b, y in ((3, 2), (14, 4), (25, 6)): degres(p, -2, 2, y, b, 1, PF, 2); [(p.box(a, y-1, b, a, y+1, b, PF), p.set(a, y+2, b, LAN)) for a in (-3, 3)]
    for b0, b1, y in ((4, 12, 2), (15, 23, 4), (26, 27, 6)): p.box(-2, y, b0, 2, y, b1, "o:pave_feuilles")
    champ(p, -23, 6, -14, 11, "citrouille", 2); champ(p, -11, 6, -5, 11, "choux", 2); champ(p, 5, 6, 13, 11, "tomates", 2); champ(p, 16, 6, 23, 11, "carrots", 2); champ(p, -23, 17, -5, 22, "wheat", 4); champ(p, 5, 17, 23, 22, "wheat", 4); champ(p, -23, -7, -12, -2, "beetroots", 0); champ(p, 12, -7, 23, -2, "potatoes", 0)
    y = 6; Q = p.sub(11, y, 29); M = Maison(Q, -11, 0, 7, 9, 0, (5, 5)); M.toit("x"); t = M.aile("n", -10, -4); M.porte("n", 0); drap(Q, -7, 4, -1, "north", "ban_petite", 1, 2) if 0 else drap(Q, -8, 5, -1, "north", "ban_roue", 2, 4); [M.fen("n", u, e) for u, e in ((-10, 0), (-6, 0), (3, 0), (0, 1), (4, 1))]; auvent(Q, 0-1, 6, 5, -1, 3, -1, True) if 0 else [Q.set(a, 5-(k+1)//2, -k, dal(TO, k % 2 == 1)) for a in range(-2, 8) for k in (1, 2)]; [Q.box(a, 1, -2, a, 3, -2, po()) for a in (-2, 7)]; cheminee(Q, 5, 6, 10, M.faite+2, 2)
    q = Piece(Q, -10, 1, 6, 8, 0, 5, [("n", 0)], [(a, b) for a in range(-10, -3) for b in (7, 8)]); M.escalier(-10, 8, "e", 0); i_cuisine(q, "e", None); q.foyer("s", 0, 2, None); q.suite("n", ["banc_fort", "panier_ble", None, None, "tonneau_fort"]); q.tapis(-7, 3, -4, 5); orne(q); q = Piece(Q, -10, 1, 6, 8, 5, 5, [], [(a, b) for a in range(-10, -2) for b in (7, 8)]); [Q.set(a, 6, 7, BAR) for a in range(-9, -5)] if 0 else None; Q.box(0, 6, 1, 0, 9, 8, TC); Q.box(0, 6, 4, 0, 7, 4, "air"); i_chambre(Piece(Q, 1, 1, 6, 8, 5, 5, [("w", 4)]), "e"); i_chambre(Piece(Q, -10, 1, -1, 6, 5, 5, [("e", 4)], []), "n"); piece(nom, Q, 0, 1, 3, 3); piece(nom+" etage", Q, -3, 6, 5, 4)
    [M.fen(c, 4, e) for c in "ew" for e in (0, 1)]; [M.fen("s", u, e) for u in (-3, 3) for e in (0, 1)]
    # la grange
    G = p.sub(-15, y, 28); M = Maison(G, -7, 0, 7, 10, 0, (6,), sol="o:terre_automne"); t = M.toit("z"); M.ouvre("n", -2, 2, 1, 4); drap(G, -5, 1, -1, "north", "grange", 2, 3) if 0 else (drap(G, -5, 1, -1, "north", "grange", 2, 3), drap(G, 4, 1, -1, "north", "grange", 2, 3)); G.box(-3, 5, 0, 3, 5, 0, po("x")); mat(G, 0, t+1, 0, 4, False); M.fen("n", -1, 0, 3, 2, dy=7, volets=False, fleurs=False); q = Piece(G, -6, 1, 6, 9, 0, 6, [("n", 0), ("n", -2), ("n", 1)]); [(G.box(a, 1, b, a, h, b, "hay_block[axis=y]"), q.pris.add((a, b))) for a, b, h in ((-6, 9, 3), (-5, 9, 2), (-4, 9, 2), (-6, 8, 2), (-5, 8, 1), (4, 9, 3), (5, 9, 3), (6, 9, 2), (6, 8, 1), (5, 8, 2))]; q.suite("w", ["caisse_fort", "sacs_farine", "tonneau_fort", "roue_charrette"]); q.suite("e", ["ratelier_outils" if 0 else "caisse_fort", "bidon_lait", "bidon_lait", "abreuvoir", "abreuvoir"]); q.poutres(5); piece(nom+" grange", G, 0, 1, 4, 4); [G.bete(a, b, k) for a, b, k in ((-3, 5, "cow"), (3, 6, "sheep"))] if y == 0 else None
    # le portique d'entree
    [p.box(a, 1, -9, a, 4, -9, po()) for a in (-4, 4)]; p.box(-5, 5, -9, 5, 5, -9, po("x")); [p.set(a, 1, -9, PF) for a in (-4, 4)]; p.set(0, 4, -9, LAP); [borne_l(p, a, 1) for a in (-6, 6)]; USED[p.rect(-26, -10, 26, 40)] = True
def ecuries(p, nom="ecuries"):
    """Les ecuries : la longue galerie des chevaux, la tour-porche et sa voute, le carrosse rouge, le foin, le corral."""
    sol_autour(p, -20, -12, 20, 11); M = Maison(p, 0, 2, 19, 10, 0, (5,), sol="o:terre_automne"); M.toit("x", sans="0"); M.ouvre("n", 1, 18, 1, 4); [p.box(a, 1, 2, a, 4, 2, po()) for a in (3, 7, 11, 15)]
    for a in (3, 7, 11, 15): p.box(a, 1, 3, a, 2, 8, PS); p.set(a, 3, 3, "spruce_fence")
    for a0 in (0, 4, 8, 12, 16): p.set(a0+1, 1, 2, "spruce_fence"); p.set(a0+2, 1, 2, "spruce_fence_gate[facing=north]"); a0 < 16 and p.set(a0+3, 1, 2, po()); p.set(a0+1, 1, 8, "hay_block[axis=y]"); p.set(a0+2, 1, 8, ob("abreuvoir")); p.set(a0+2, 4, 5, LAP); p.set(a0+3, 4, 1, LAM+"[facing=north]") if a0 < 16 else None
    p.box(1, 1, 9, 18, 4, 9, PS); [p.set(a, 2, 9, ob(n)) for a, n in ()]; X_ = [(2, 5), (6, 5), (10, 5), (14, 5)]; [MOBS.append([*(lambda q: (q[0], p.y+1, q[1]))(p.at(a, b)), "horse"]) for a, b in X_]
    appentis(p, 0, 20, 1, 3, 5, "n")
    # la tour-porche
    T_ = Maison(p, -11, 0, 0, 10, 0, (6, 5), sol="o:pave_automne", pierre=1); T_.ouvre("n", -9, -2, 1, 5); T_.ouvre("s", -9, -2, 1, 5); [p.set(a, 5, b, PF) for a in (-9, -2) for b in (0, 10)]; [p.set(a, 5, b, esc(PF, f, True)) for a, f in ((-8, "west"), (-3, "east")) for b in (0, 10)]; [p.set(a, 4, b, esc(PF, f, True)) for a, f in ((-9, "west"), (-2, "east")) for b in (0, 10)]; [T_.fen("n", u, 1) for u in (-9, -4)]; [T_.ban("n", u, 2, "ban_petite", 1, 2) for u in (-10, -1)]; y2 = 11; p.murs(-12, y2, -1, 1, y2, 11, po("x")); t = croupe(p, -11, 0, 0, 10, 12, ov=1, coupe=4); Q = p.sub(-5, 15, 5); Q.box(-2, 0, -2, 1, 3, 2, "air"); Q.murs(-2, 0, -2, 1, 2, 2, TC); Q.coins(-2, 0, -2, 1, 2, 2, po()); Q.murs(-2, 3, -2, 1, 3, 2, po("x")); [Q.set(a, 1, -2, FEN+"[facing=north]") for a in (-1, 0)]; t = croupe(Q, -2, -2, 1, 2, 4, ov=1); mat(Q, 0, t, 0, 5)
    [p.set(-10 if 0 else -1, y, 9, "ladder[facing=north]") for y in range(1, 7)]; q = Piece(p, -10, 1, -1, 9, 6, 5, [], [(-1, 9), (-1, 8)]); i_chambre(q, "w"); p.set(-6, 5, 5, LAP); piece(nom, p, -5, 1, 2, 3); piece(nom+" etage", p, -5, 7, 5, 4)
    # le carrosse
    C_ = p.sub(-6, 0, 3); C_.box(-1, 1, 0, 1, 1, 4, PS); C_.box(-1, 2, 1, 1, 3, 4, "o:planches_sombres"); [C_.set(s*1, 3, b, FEN+f"[facing={'east' if s > 0 else 'west'}]") for s in (-1, 1) for b in (2, 3)]; C_.box(-1, 4, 1, 1, 4, 4, RU); C_.box(-1, 5, 2, 1, 5, 3, dal(RU)); [C_.set(s*2, 1, b, ob("roue_charrette", "east")) for s in (-1, 1) for b in (0, 4)]; C_.set(0, 2, 0, "o:banc_fort[facing=north]"); [C_.set(a, 2, 0, LAN) for a in (-1, 1)]
    # le foin, le corral, les tonneaux
    for a, b, h in ((9, -1, 1), (10, -1, 2), (11, -1, 1), (5, -3, 1), (-14, 3, 2), (-14, 4, 1)): p.box(a, 1, b, a, h, b, "hay_block[axis=x]")
    for a in range(5, 20): p.set(a, 1, -10, "spruce_fence"); p.set(a, 1, -4, "spruce_fence") if a not in (11, 12) else None
    [p.set(a, 1, b, "spruce_fence") for a in (5, 19) for b in range(-9, -4)]; p.set(12, 1, -9, ob("abreuvoir")); p.set(13, 1, -9, ob("abreuvoir")); q_ = p.rect(6, -9, 18, -5); T[q_] = pid("o:herbe_feuilles"); [MOBS.append([*(lambda q: (q[0], p.y+1, q[1]))(p.at(a, b)), "horse"]) for a, b in ((9, -7), (15, -7))]; cageots(p, -16, -3, 1, 2); cageots(p, 1, -2, 1, 2); borne_l(p, 4, -10); borne_l(p, -13, -9); [p.set(a, 1, 1, ob("selle")) for a in (13, 17)]
def roue_eau(p, a, b, y, f="north"): p.set(a, y, b, f"o:moyeu_roue[facing={f}]")
def scierie(p, nom="scierie"):
    """La scierie au bord de l'eau : la roue, la grande halle, la terrasse de la scie sur pilotis, la grue a rondins, les tas de bois. L'eau est du cote e (+a)."""
    sol_autour(p, -16, -7, 8, 12); M = Maison(p, -4, 0, 9, 11, 0, (6,), sol="o:pave_automne"); M.toit("z"); drap(p, 2, 7, -1, "north", "ban_roue", 2, 4) if 0 else drap(p, 2, 6, -1, "north", "ban_roue", 2, 4); M.porte("n", 5); [M.fen("n", u, 0) for u in (-2,)]; cheminee(p, 6, 8, 6, M.faite+2, 2); q = Piece(p, -3, 1, 8, 10, 0, 6, [("n", 5), ("w", 5)]); q.suite("s", ["planches_pile", "planches_pile", "rondins", "rondins", None, "tas_bois", "tas_bois", "etabli_fort"]); q.suite("e", ["etabli_fort", None, "caisse_fort", "tonneau_fort"]); [p.set(a, 1, 5, ob("table_fort", "north")) for a in (1, 2, 3, 4)]; p.set(2, 2, 5, ob("lame_scie", "east")); [p.set(a, 2, 5, ob("rondins", "east")) for a in (4,)]; q.poutres(4); M.ouvre("w", 5, 6, 1, 3); piece(nom, p, 5, 1, 2, 3); [q.m("s", u, "ratelier_outils", 3, 0, False) for u in (0, 3, 6)]
    # la terrasse couverte
    p.box(-4, 0, -6, 9, 0, -1, PM); appentis(p, -3, 8, -1, 5, 5, "n"); [p.box(a, 1, -5, a, 2, -5, po()) for a in (-3, 3, 8)]; [p.set(a, 3, -3, LAP) for a in (0, 6)]; [p.set(a, 1, -3, ob("table_fort")) for a in (-2, -1, 0, 1)]; p.set(0, 2, -3, ob("lame_scie", "east")); p.set(-2, 2, -3, ob("rondins", "east")); [p.set(a, 1, -6, "spruce_fence") for a in range(6, 10)]; [p.set(9, 1, b, "spruce_fence") for b in range(-6, 0)]
    # la roue, sur son canal
    roue_eau(p, 12, 5, 1, "east"); p.box(10, 1, 5, 11, 1, 5, po("x")); [p.box(14, -6, b, 14, 2, b, PF) for b in (5,)]; [p.set(a, 1, 5, po("x")) for a in (13, 14)]
    # la grue et les abris
    grue(p, -12, 3, 1, 6, "n", "rondins", 9); [p.box(a, 1, b, a, 3, b, po()) for a in (-15, -8) for b in (6, 11)]; appentis(p, -16, -7, 6, 6, 5, "s") if 0 else croupe(p, -15, 6, -8, 11, 4); [p.set(a, y, b, ob("rondins" if a < -11 else "tas_bois")) for a in (-14, -13, -12, -11, -10, -9) for b in (9, 10) for y in ((1, 2) if a % 3 else (1,))]; [p.set(a, y, -3, ob("planches_pile")) for a in (-10, -11) for y in (1, 2)]; [p.set(a, 1, -5, ob("rondins")) for a in (-14, -13)]; lampadaire(p, -7, -6); borne_l(p, -15, -6); cageots(p, -7, 1, 1, 2, (0, 1))
def vigne(p, nom="vigne"):
    """Le vignoble : le chai de pierre voute sous la maison, le pressoir sous son appentis, les rangs de vigne et le verger de pommiers."""
    sol_autour(p, -24, -10, 24, 0); M = Maison(p, -14, 2, -3, 13, 0, (6, 5), pierre=1, sol="o:pave_automne"); t = M.toit("z"); M.ouvre("n", -11, -6, 1, 4); [p.set(a, 4, 2, esc(PF, f, True)) for a, f in ((-11, "west"), (-6, "east"))]; p.box(-10, 5, 2, -7, 5, 2, "air"); [p.set(a, 5, 2, esc(PF, f, True)) for a, f in ((-10, "west"), (-7, "east"))]; drap(p, -9, 8, 1, "north", "ban_cerf", 2, 3); [M.fen("n", u, 1, 2, 2) for u in (-13, -6)]; q = Piece(p, -13, 3, -4, 12, 0, 6, [("n", -9), ("n", -11), ("n", -7)], [(a, b) for a in range(-13, -6) for b in (11, 12)] if 0 else [(-4, 12), (-4, 11)]); [(p.set(a, y, 11, ob("tonneau_couche")), q.pris.add((a, 11))) for a in range(-12, -5) for y in ((1, 2, 3) if a % 3 else (1, 2))]; q.suite("w", ["tonneau_fort", "cageot_raisin", "tonneau_couche", "tonneau_couche", "tonneau_fort"]); q.suite("e", ["etagere_bouteilles", "etagere_bouteilles", None, "tonneau_couche"]); p.set(-8, 5, 7, LAP); [p.set(-4, y, 12, "ladder[facing=north]") for y in range(1, 7)]; q = Piece(p, -13, 3, -4, 12, 6, 5, [("e", 7)], [(-4, 12), (-4, 11)]); i_logis(q, "w", None); piece(nom, p, -8, 1, 5, 4); piece(nom+" etage", p, -7, 7, 7, 4); cheminee(p, -13, 9, 11, t+1, 2)
    # le pressoir sous son toit
    A = p.sub(4, 0, 2); [A.box(a, 1, b, a, 3, b, po()) for a in (-6, 6) for b in (0, 8)]; [A.set(a, 1, 0, PF) for a in (-6, 6)]; toit(A, -6, 0, 6, 8, 4, "z", mur=PS); A.box(-6, 1, 8, 6, 3, 8, PF); A.set(0, 1, 4, ob("pressoir")); [A.set(a, 1, 7, ob(n)) for a, n in ((-4, "tonneau_fort"), (-3, "tonneau_couche"), (-2, "cageot_raisin"), (2, "cageot_raisin"), (3, "cageot_pommes"), (4, "tonneau_couche"))]; A.set(0, 1, 2, ob("abreuvoir")); [A.set(a, 3, 0 if 0 else -1, LAM+"[facing=north]") for a in (-6, 6)]; USED[A.rect(-7, -1, 7, 9)] = True; piece(nom+" pressoir", A, 3, 1, 3, 2)
    # la terrasse : les vignes en rangs
    for k, b in enumerate((3, 6, 9, 12, 15, 18)):
        [p.set(a, 1, b, ob("vigne_palissee")) for a in range(13, 26) if a != 19]; USED[p.rect(12, b-1, 26, b+1)] = True
    [p.set(a, 1, 1, "spruce_fence") for a in range(12, 27) if a not in (18, 19, 20)]; [p.set(26, 1, b, "spruce_fence") for b in range(1, 21)]; [p.set(12, 1, b, "spruce_fence") for b in range(12, 21)]
    for a, b in ((-20, 6), (-20, 13), (-19, 20), (-11, 19), (-3, 18), (4, 17), (-26, 9) if 0 else (6, 23)): poser_arbre(p, a, b, "moyen", 4); USED[p.rect(a-1, b-1, a+1, b+1)] = True; [p.libre(a+int(RK.integers(-3, 4)), int(RK.integers(4, 7)), b+int(RK.integers(-3, 4)), ob("cageot_pommes")) for _ in range(0)]; p.set(a+1, 1, b, ob("cageot_pommes")) if ha(.5) else None
    [p.set(a, 1, -7, "spruce_fence") for a in range(-22, -12)]; cageots(p, -16, 0, 1, 1); cageots(p, -1, 1, 1, 2); borne_l(p, -10, -8); borne_l(p, 8, -8); borne_l(p, 20, -5)
def auberge_riviere(p, nom="auberge de la riviere"):
    """L'auberge au bord de la riviere : grande galerie, auvents rayes, et la tour-porte crenelee qui garde le pont."""
    sol_autour(p, -18, -9, 17, 12); M = Maison(p, -2, 0, 15, 10, 0, (5, 5)); M.toit("x", sans="0"); M.aile("n", 7, 13); M.aile("n", 0, 4); M.porte("n", 4); M.balcon("n", -2, 16, 1, 3, porte=5); [M.fen("n", u, e, 2, 2, fleurs=bool(e)) for u in (0, 8, 12) for e in (0, 1)]; auvent(p, 9, 16, 4, -4, 2, -1, True, 0); auvent(p, -1, 3, 4, -4, 2, -1, True, 0); [tablee(p, a, b, 2) for a, b in ((11, -5 if 0 else -2), (-1, -2), (7, -7), (13, -7))]; cheminee(p, 12, 7, 10, M.faite+2, 2); q = Piece(p, -1, 1, 14, 9, 0, 5, [("n", 4)], [(a, b) for a in range(-1, 6) for b in (8, 9)]); M.escalier(-1, 9, "e", 0); i_taverne(q, "w", "e") if 0 else i_taverne(q, "e", "s") if 0 else None
    for u in range(1, 10): q.m("e", u, tire(["etagere_bouteilles", "tonneau_couche"])); q.m("e", u, "etagere_bouteilles", 2, 0, False); u > 1 and q.m("e", u, "comptoir_fort", 1, 2); u % 2 and q.m("e", u, "tabouret_rouge", 1, 3)
    q.foyer("s", 6, 3, "grande_roue"); [(p.set(a+i, 1, 4, ob("table_chemin")), p.set(a+i, 2, 4, ob(tire(["repas", "chopes_biere", "bougies"]))), [p.set(a+i, 1, 4+k, ob("tabouret_fort")) for k in (-1, 1)]) for a in (1, 6) for i in (0, 1)]; q.poutres(); piece(nom, p, 4, 1, 2, 2); p.box(5, 6, 1, 5, 9, 7, TC) if 0 else p.box(7, 6, 1, 7, 9, 9, TC); p.box(7, 6, 5, 7, 7, 5, "air"); i_chambre(Piece(p, 8, 1, 14, 9, 5, 5, [("w", 5)]), "e"); i_chambre(Piece(p, -1, 1, 6, 7, 5, 5, [("n", 5), ("e", 5)]), "w"); [p.set(a, 6, 8, BAR) for a in range(1, 4)] if 0 else None; piece(nom+" etage", p, 5, 6, 4, 3); [M.fen("e", b, e) for b in (3, 7) for e in (0, 1) if e]; [M.fen("s", u, 1) for u in (2, 9)]
    # la tour-porte
    G = p.sub(-10, 0, 0); G.box(-6, 0, 0, 6, 9, 8, PF); G.box(-2, 1, 0, 2, 4, 8, "air"); G.box(-2, 0, 0, 2, 0, 8, "o:pave_feuilles"); [G.set(a, 4, b, esc(PF, f, True)) for a, f in ((-2, "west"), (2, "east")) for b in range(0, 9)]; [G.set(a, 5, b, "air") for a in (-1, 0, 1) for b in range(0, 9)]; [G.set(a, 5, 4, ob("herse")) for a in (-1, 0, 1)]; [G.set(a, 4, 4, ob("herse_pointes")) for a in (-1, 0, 1)]; [drap(G, a, 3, -1, "north", "ban_roue", 2, 4) for a in (-5, 4)]; [G.set(s*3, 3, -1, LAM+"[facing=north]") for s in (-1, 1)]
    G.murs(-6, 10, 0, 6, 10, 8, PF); [G.set(a, 10, b, "air") for a in range(-5, 6, 2) for b in (0, 8)]; [G.set(a, 10, b, "air") for a in (-6, 6) for b in (1, 3, 5, 7)]; G.box(3, 1, 3, 5, 9, 6, "air"); G.box(3, 0, 3, 5, 0, 6, DF); G.box(6, 1, 4, 6, 2, 4, "air") if 0 else G.box(3, 1, 8, 4, 2, 8, "air") if 0 else None; [G.set(5, y, 6, "ladder[facing=north]") for y in range(1, 10)]; G.box(2, 1, 5, 2, 2, 5, "air"); G.set(2, 1, 5, "dark_oak_door[facing=east,half=lower,hinge=left]"); G.set(2, 2, 5, "dark_oak_door[facing=east,half=upper,hinge=left]"); G.box(3, 9, 3, 5, 9, 6, "air"); G.box(3, 9, 3, 4, 9, 6, PF); G.box(5, 9, 3, 5, 9, 5, PF)
    G.coins(-3, 10, 1, 1, 13, 5, po()); G.murs(-3, 11 if 0 else 14, 1, 1, 14, 5, po("x")); G.murs(-3, 11, 1, 1, 11, 5, BAR) if 0 else None; t = croupe(G, -3, 1, 1, 5, 15, ov=1); mat(G, -1, t, 3, 5); G.set(-1, 13, 3, LAP); G.set(-1, 14, 3, PS); piece(nom+" tour", G, 3, 10, 5, 3); USED[p.rect(-18, -5, 17, 12)] = True; borne_l(p, -14, -7); borne_l(p, -5, -8); lampadaire(p, 16, -8)
def vigie(p, nom="vigie"):
    """La tour de guet : pierre en bas, bois et platre au-dessus, l'escalier de bois qui tourne autour, la haute galerie aux lanternes."""
    for r, h in ((5, 1), (4, 3)): p.box(-r, 0, -r, r, h, r, PF); [p.box(x, 0, z, x, h, z, "air") for x in (-r, r) for z in (-r, r)]
    p.box(-3, 4, -3, 3, 4, 3, PF); p.box(-2, 1, -2, 2, 15, 2, TC); p.coins(-2, 4, -2, 2, 15, 2, po()); p.box(-1, 5, -1, 1, 15, 1, "air"); degres(p, -1, 1, 4, -4, 1); p.box(-1, 5, -3, 1, 8, -3, "air")
    USED[p.rect(-7, -8, 7, 7)] = True
    # l'escalier de bois autour, de la plate-forme de pierre jusqu'en haut
    ring = [(3, z) for z in range(-3, 3)]+[(x, 3) for x in range(3, -3, -1)]+[(-3, z) for z in range(3, -3, -1)]+[(x, -3) for x in range(-3, 3)]; F_ = ["south"]*6+["west"]*6+["north"]*6+["east"]*6; y0 = 4; y2 = 16
    for k in range(24):
        x, z = ring[k]; h = y0+(k+1)//2; p.set(x, h+1 if 0 else y0+1+k//2, z, dal(PM, k % 2 == 1)); ox, oz = (1, 0) if k < 6 else (0, 1) if k < 12 else (-1, 0) if k < 18 else (0, -1); p.set(x+ox, y0+1+k//2+(0 if k % 2 == 0 else 1), z+oz, "spruce_fence"); k % 6 == 0 and p.set(x+ox, y0+k//2, z+oz, ob("console_bois", {(1, 0): "east", (0, 1): "south", (-1, 0): "west", (0, -1): "north"}[(ox, oz)]))
    p.box(-4, y2, -4, 4, y2, 4, PM); p.murs(-4, y2, -4, 4, y2, 4, po("x")); [p.box(s*4, y2, -3, s*4, y2, 3, po("z")) for s in (-1, 1)]; p.box(-4, y2+1, -4, 4, y2+5, 4, "air"); p.murs(-4, y2+1, -4, 4, y2+1, 4, BAR); p.coins(-3, y2+1, -3, 3, y2+4, 3, po()); [p.set(x, y2+1, z, po()) for x in (-4, 4) for z in (-4, 4)]; [p.set(x, y2, z, "air") for x, z in [(a, -3) for a in range(-3, 1)]+[(-3, -2)]]; p.set(2, y2, -3, dal(PM, True)); p.set(1, y2, -3, dal(PM)); p.murs(-3, y2+5, -3, 3, y2+5, 3, po("x")); t = croupe(p, -3, -3, 3, 3, y2+6, ov=2); mat(p, 0, t, 0, 5); p.set(0, y2+5, 0, PS); p.set(0, y2+4, 0, LAP); [p.set(x, y2+5, z, LAP) for x in (-4, 4) for z in (-4, 0, 4)]; p.set(0, y2+1, 3, ob("longue_vue_or", "south")); p.set(-2, y2+1, 2, ob("caisse_fort")); [p.set(x, 10, z, FEN+f"[facing={f}]") for x, z, f in ((0, -2, "north"), (2, 0, "east"), (0, 2, "south"), (-2, 0, "west"))]; piece(nom, p, 2, y2+1, 0, 2)
def camp(p, nom="camp"):
    """Le camp dans les arbres : le geant blanc aux feuilles rouges et or, ses plates-formes, les ponts de corde, les tentes rayees, le feu."""
    USED[p.rect(-24, -22, 24, 20)] = True; bl = "o:tronc_bouleau[axis=y]" if 0 else "stripped_birch_wood"
    for y in range(-1, 22):
        r = 3.4 if y < 1 else 2.7 if y < 5 else 2.2 if y < 14 else 2.6 if y < 17 else 3.4
        for x in range(-4, 5):
            for z in range(-4, 5):
                if x*x+z*z <= r*r+.4*float(hsh(np.array(x+9), np.array(z+y//3), 5))*3: p.set(x, y, z, bl)
    for a in range(5): t = a/5*6.28+.3; [p.set(int(round(np.cos(t)*(3+k*.8))), max(-1, 1-k), int(round(np.sin(t)*(3+k*.8))), bl) for k in range(3)]
    R = np.random.default_rng(66); cm = [FE[0], FE[1], FE[3]]
    for i in range(9):
        t = i/9*6.28; L = 6.5 if i % 3 else 8.5; x, z = np.cos(t)*L, np.sin(t)*L; y = 20+(i % 3)*1.6; [p.set(int(round(x*k)), int(round(16+(y-16)*k)), int(round(z*k)), bl) for k in np.linspace(.2, 1, 10)]; c = cm[2] if z < 0 and x > 2 or i % 4 == 1 else cm[i % 2]
        for dx in range(-7, 8):
            for dz in range(-7, 8):
                for dy in range(-3, 5):
                    if (dx/5.6)**2+(dz/5.6)**2+(dy/(3.6 if dy > 0 else 2.2))**2 < .85+.35*R.random(): p.libre(int(round(x))+dx, int(round(y))+dy+1, int(round(z))+dz, c)
    # la plate-forme de l'arbre et son escalier en spirale
    y1 = 11
    for x in range(-6, 7):
        for z in range(-6, 7):
            k = np.hypot(x, z)
            if k < 6.3 and p.get(x, y1, z) <= 1 or k < 6.3 and k > 2.8: p.set(x, y1, z, PM); [p.set(x, y1+j, z, "air") for j in (1, 2, 3)]; k > 5.4 and p.set(x, y1+1, z, "spruce_fence")
    pts = [(np.cos(t)*4.6, np.sin(t)*4.6) for t in np.linspace(.3, .3+5.4, 200)]; vus = []
    for x, z in pts: q = (int(round(x)), int(round(z))); q in vus or vus.append(q)
    n = len(vus); mr = np.linspace(1, y1*2, n)
    for (x, z), h in zip(vus, mr):
        h = int(round(h)); p.set(x, h//2+(h % 2) if 0 else (h+1)//2, z, dal(PM, h % 2 == 0)); [p.set(x, (h+1)//2+j, z, "air") for j in (1, 2, 3)]
        for ox, oz in ((1, 0), (-1, 0), (0, 1), (0, -1)): (x+ox, z+oz) not in vus and np.hypot(x+ox, z+oz) > 4.9 and (h+1)//2 < y1-1 and p.libre(x+ox, (h+1)//2+(1 if h % 2 == 0 else 0), z+oz, "spruce_fence")
        # l'elargissement vers le tronc
        xx, zz = int(round(x*.78)), int(round(z*.78)); (xx, zz) not in vus and p.get(xx, (h+1)//2, zz) <= 1 and (p.set(xx, (h+1)//2, zz, dal(PM, h % 2 == 0)), [p.set(xx, (h+1)//2+j, zz, "air") for j in (1, 2, 3)])
    # les deux plates-formes et leurs ponts de corde
    for a, b, y in ((-17, -4, 11), (17, 0, 11)):
        s = 1 if a > 0 else -1; [p.box(a+x, 0, b+z, a+x, y+4, b+z, po()) for x in (-3, 3) for z in (-3, 3)]; p.box(a-3, y, b-3, a+3, y, b+3, PM); p.murs(a-3, y+1, b-3, a+3, y+1, b+3, "spruce_fence"); p.coins(a-3, y+1, b-3, a+3, y+1, b+3, po())
        for i in range(-4, 5): c = RU if i % 2 == 0 else EC; [p.set(a+i, y+5, b+k, dal(c, True) if abs(k) == 4 or abs(i) == 4 else dal(c) if 0 else c) for k in range(-4, 5)]
        [p.set(a+x, y+4, b+z, LAP) for x in (-2, 2) for z in (-2, 2)]; drap(p, a, y-4, b-4, "north", "ban_petite", 1, 2) if 0 else drap(p, a, y-3, b-4, "north", "ban_rayee", 1, 3); p.set(a+s*2, y+1, b+2, ob("caisse_fort")); p.set(a+s*2, y+1, b-2, ob("tonneau_fort"))
        x0, z0 = s*6, 0; x1, z1 = a-s*3, b; m_ = 40; vu = set()
        for t in np.linspace(0, 1, m_):
            x, z = int(round(x0+(x1-x0)*t)), int(round(z0+(z1-z0)*t)); h = y1*2+1+((y-y1)*2)*t-2*np.sin(np.pi*t); h = int(round(h))
            for k in (0, 1):
                if (x, z+k) in vu: continue
                vu.add((x, z+k)); p.set(x, h//2, z+k, dal(PM, h % 2 == 1) if h < y*2+1 else PM); [p.set(x, h//2+j, z+k, "air") for j in (1, 2, 3)]
            [p.libre(x, h//2+1, z+k, "spruce_fence") for k in (-1, 2) if (x, z+k) not in vu and abs(x) > 6]
        [p.set(x1, y+1, z1+k, "air") for k in (0, 1)]; [p.set(x0, y1+1, k, "air") for k in (0, 1)]; [p.set(x0-s, y1+1, k, "air") for k in (0, 1)]; piece(nom+f" {'est' if s > 0 else 'ouest'}", p, a, y+1, b, 2)
    [p.set(int(round(np.cos(t)*5.8)), y1-1, int(round(np.sin(t)*5.8)), LAP) for t in (.6, 1.6, 2.6, 3.7, 5.7)]
    # les tentes et le feu
    for a, b in ((-12, -14), (11, -13), (14, 13)):
        T_ = p.sub(a, 0, b)
        for i in range(-3, 4):
            c = RU if abs(i) in (0, 1) and 0 else (RU if i % 2 == 0 else EC)
            for z in range(0, 7): c = RU if z in (2, 3, 4) and 0 else (EC if z in (0, 1, 5, 6) else RU); h = 4-abs(i); T_.set(i, h, z, (esc(c, "west" if i > 0 else "east") if i else c)); 0 < abs(i) and h > 1 and T_.box(i, 1, z, i, h-1, z, "air") if abs(i) < 3 else None
        [T_.box(i, 1, 6, i, 3-abs(i), 6, EC) for i in (-2, -1, 0, 1, 2) if 3-abs(i) > 0]; T_.box(0, 1, 0, 0, 3, 5, "air"); T_.set(-1, 1, 4, ob("lit_fort_tete")); T_.set(-1, 1, 3, ob("lit_fort_pied")); T_.set(1, 1, 5, ob("caisse_fort")); T_.set(1, 1, 4, ob("tonneau_fort")); T_.set(0, 3, 3, LAP); T_.set(1, 1, 2, ob("tapis_fort_c")) if 0 else None; piece(nom+" tente", T_, 0, 1, 1, 1)
    F_ = p.sub(0, 0, -14); F_.set(0, 1, 0, "campfire[facing=north,lit=true]"); [F_.set(x, 1, z, PF if (x+z) % 2 else dal(PF)) for x in (-1, 0, 1) for z in (-1, 0, 1) if (x, z) != (0, 0)]; [F_.set(x, 1, z, ob("banc_fort", f)) for x, z, f in ((-1, -3, "north"), (0, -3, "north"), (3, 0, "east"), (3, 1, "east"), (-3, 0, "east"), (-3, 1, "east"))]; F_.set(2, 1, 3, ob("tonneau_fort")); F_.set(-3, 1, 3, ob("caisse_fort")); solide(p, -6, -19, 6, -8, "o:terre_automne"); solide(p, -2, -9, 3, -4, "o:terre_automne") if 0 else None; piece(nom, p, 3, y1+1, -4, 3)
def moulin_eau(p, nom="moulin a eau"):
    """Le moulin a eau : la maison haute, l'aile basse et son auvent, le ponton, la grande roue dans le courant. L'eau est du cote w (-a)."""
    sol_autour(p, -6, -6, 13, 11); M = Maison(p, -6, 1, 3, 11, 0, (5, 5)); M.toit("z"); M.fen("n", -3, 1, 3, 2); M.fen("n", -3, 0, 3, 2); cheminee(p, 1, 8, 10, M.faite+2, 2) if 0 else None; A = Maison(p, 3, 3, 12, 10, 0, (5,)); A.toit("x", sans="0"); A.porte("n", 6); A.fen("n", 9, 0); cheminee(p, 9, 7, 5, A.faite+3, 2); auvent(p, 8, 13, 4, 2, 3, -1, True); [p.set(a, 1, 1, ob(n)) for a, n in ((9, "sacs_farine"), (10, "caisse_fort"), (11, "tonneau_fort"))]; tablee(p, 10, -2, 2)
    p.box(3, 1, 6, 3, 2, 6, "air"); q = Piece(p, 4, 4, 11, 9, 0, 5, [("n", 6), ("w", 6)]); i_boulanger(q, "s"); q = Piece(p, -5, 2, 2, 10, 0, 5, [("e", 6)], [(a, b) for a in range(-5, 2) for b in (9, 10)]); M.escalier(-5, 10, "e", 0); p.box(-3, 1, 5, -2, 1, 6, PF); [p.set(a, 2, b, dal(PF)) for a in (-3, -2) for b in (5, 6)]; p.box(-5, 2, 5, -4, 2, 5, po("x")); q.suite("n", ["sacs_farine", "sacs_farine", "panier_ble", None, "tonneau_fort"]); q.poutres(); q = Piece(p, -5, 2, 2, 10, 5, 5, [], [(a, b) for a in range(-5, 3) for b in (9, 10)]); i_chambre(q, "n", False) if 0 else i_chambre(q, "e"); M.fen("s", -3, 1); piece(nom, p, 6, 1, 5, 2); piece(nom+" meule", p, 0, 1, 4, 3); piece(nom+" etage", p, 0, 6, 5, 4)
    roue_eau(p, -9, 5, 1, "west"); p.box(-8, 1, 5, -7, 1, 5, po("x")); p.box(-11, -5, 5, -11, 2, 5, PF); [p.set(a, 1, 5, po("x")) for a in (-10, -11)]; cageots(p, 5, 1, 1, 1); borne_l(p, 12, -5)
def pont_pierre(p, L, w=2, h=4):
    """Un petit pont de pierre en dos d'ane ; il suit a, de -L a L."""
    w4 = L-5
    for a in range(-L, L+1):
        y = int(round(h*np.sqrt(max(0, 1-(a/(L+1))**2))*2)); y0 = y//2
        for b in range(-w-1, w+2): p.set(a, y0, b, PF if abs(b) > w else dal("o:pave_feuilles") if y % 2 == 0 and 0 else "o:pave_feuilles"); (p.box(a, -9, b, a, y0-1, b, PF) if abs(a) > w4 else p.box(a, min(y0-1, int(round(y0-1-6*(a/(w4+.5))**4))), b, a, y0-1, b, PF)) if 1 else None; p.set(a, y0-1, b, PF); p.box(a, y0+1, b, a, y0+4, b, "air")
        [p.set(a, y0+1, b, PF if a % 4 == 0 else dal(PF)) for b in (-w-1, w+1)]; a % 8 == 0 and [p.set(a, y0+2, b, LAN) for b in (-w-1, w+1)]
    USED[p.rect(-L, -w-1, L, w+1)] = True
if __name__ == "__main__":
    H[:] = 70; T[:] = o("herbe_feuilles"); U[:] = o("roc_gris"); WL[:] = 0; import json; L = sys.argv[1].split(","); k = 0
    for n in L: (lambda P_: globals()[n](P_))(P(k*70, 70 if n != "pont_fort" else 84, 0)); k += 1
    vieillir(); finir(); print(len(LOGIS))
    for n, (c, t, *r) in json.loads(sys.argv[2]).items(): vue(f"/tmp/a/{n}.png", c, t, *(r or (900, 560, 60)))
