"""Les objets de l'ile d'automne (2.3) : bannieres, pavillons, lanternes, tonneaux, roues, meubles du fort, plantes. Charge par ile23_blocs.py."""
def grille(mask, z0, z1, m, px=2, x0=-16, y0=-16):
    """Un dessin en carres (True = plein, ligne 0 en haut) devient des paves : la roue, les bois de cerf... tout reste en cubes."""
    M_ = np.array(mask, bool).copy(); h, w = M_.shape; o = []
    for i in range(h):
        for j in range(w):
            if not M_[i, j]: continue
            a = j
            while a < w and M_[i, a]: a += 1
            b = i+1
            while b < h and M_[b, j:a].all(): b += 1
            M_[i:b, j:a] = False; o.append(f"{m} {x0+(w-a)*px} {y0+(h-b)*px} {z0} {x0+(w-j)*px} {y0+(h-i)*px} {z1}")
    return ";".join(o)
def roue_(n, r, ep=1.6, moyeu=2.6, ray=8, poignee=0, lr=.62, dedans=0):
    """Une roue : jante, rayons, moyeu, poignees de barre."""
    y, x = np.mgrid[0:n, 0:n]; c = (n-1)/2; d = np.hypot(x-c, y-c); a = np.arctan2(y-c, x-c); q = (np.abs(d-r) < ep/2) | (d < moyeu)
    if dedans: q |= np.abs(d-dedans) < ep/2
    for k in range(ray): t = k*2*np.pi/ray; u, v = (x-c)*np.cos(t)+(y-c)*np.sin(t), -(x-c)*np.sin(t)+(y-c)*np.cos(t); q |= (u > 0) & (u < r+poignee) & (np.abs(v) < lr+(.35 if k % 2 and ray == 8 else 0))
    return q
MAT.update(po="@poutre_sombre", pm="@poutre_miel", pl="@planches_miel", ps="@planches_sombres", fo="@pierre_fort", tO="@tuile_or", ru="@toile_rubis", ec="@toile_ecrue", rr="@roc_gris", fr_="@feuilles_rubis", fa_="@feuilles_ambre", fg_="@feuilles_or", fv_="@feuilles_olive")
for n, c, k in (("acier_mat", (62, 62, 72), .10), ("or_mat", (236, 176, 48), .10), ("cuir_mat", (150, 92, 48), .10), ("bois_cerf_mat", (226, 206, 170), .10), ("citrouille_mat", (226, 122, 28), .14), ("pomme_mat", (196, 34, 34), .14), ("raisin_mat", (108, 40, 110), .20), ("braise_mat", (255, 170, 52), .10), ("verre_chaud", (255, 214, 112), .06), ("poisson_mat", (138, 158, 178), .16), ("corde_mat", (190, 150, 92), .16), ("pain_dore", (214, 150, 66), .12), ("couvre_lit", (176, 26, 40), .08), ("oreiller", (240, 232, 220), .05), ("vert_mat", (112, 140, 46), .2), ("cuivre_mat", (206, 116, 64), .10), ("fourrure_mat", (150, 108, 70), .16), ("biere_mat", (244, 176, 52), .06), ("noir_mat", (34, 32, 40), .12)):
    add(n, "texture", (lambda c, k: lambda r: im2(c, 1-k/2+k*(dou(r, 4)*.6+r.random((32, 32))*.4)))(c, k), "", "")
MAT.update(AC="@acier_mat", OR="@or_mat", CU="@cuir_mat", BC="@bois_cerf_mat", CI="@citrouille_mat", PO="@pomme_mat", RA="@raisin_mat", BZ="@braise_mat", VC="@verre_chaud", PS="@poisson_mat", CO="@corde_mat", PD="@pain_dore", CL="@couvre_lit", OL="@oreiller", VM="@vert_mat", CV="@cuivre_mat", FO="@fourrure_mat", BI="@biere_mat", NO="@noir_mat"); BRILLE |= {"BZ", "VC"}
# ------------------------------------------------------------------ les lanternes : une cage de fer, un verre dore
LANT = "AC {a} {y0} {a} {b} {y1} {b};VC {c} {y1} {c} {d} {y2} {d};AC {a} {y2} {a} {b} {y3} {b};AC 6.4 {y3} 6.4 9.6 {y4} 9.6;"+";".join("AC {%s} {y1} {%s} {%s} {y2} {%s}" % q for q in (("a", "a", "e", "e"), ("f", "a", "b", "e"), ("a", "f", "e", "b"), ("f", "f", "b", "b")))
def lant(y=0, k=1.): return LANT.format(a=round(8-4.6*k, 1), b=round(8+4.6*k, 1), c=round(8-3.6*k, 1), d=round(8+3.6*k, 1), e=round(8-3.4*k, 1), f=round(8+3.4*k, 1), y0=y, y1=y+1.4, y2=y+9.4*k, y3=y+9.4*k+1.8, y4=y+9.4*k+3.4)
meuble("lanterne_fort", lant(), "Lanterne du fort", "Fort Lantern", bx=[[3, 0, 3, 13, 13, 13]], tool="pickaxe", lum=15)
meuble("lanterne_fort_pendue", lant(1)+";AC 7.2 13.8 7.2 8.8 16 8.8", "Lanterne du fort suspendue", "Hanging Fort Lantern", bx=[[3, 1, 3, 13, 15, 13]], tool="pickaxe", lum=15)
meuble("lanterne_fort_mur", ";".join(" ".join([q.split()[0]]+[str(round(float(v)+(3 if i in (2, 5) else 0), 1)) for i, v in enumerate(q.split()[1:7])]) for q in lant(0, .86).split(";"))+";po 6.6 11 11 9.4 13.4 16;po 6 5 15 10 15 16", "Lanterne murale du fort", "Fort Wall Lantern", mur=True, lum=15)
meuble("poteau_fin", "po 5.5 0 5.5 10.5 16 10.5", "Poteau fin", "Slim Post", bx=[[5.5, 0, 5.5, 10.5, 16, 10.5]])
meuble("poteau_socle", "fo 3 0 3 13 5 13;po 5.5 5 5.5 10.5 16 10.5", "Poteau sur socle", "Footed Post", bx=[[3, 0, 3, 13, 16, 13]])
meuble("console_bois", "ps 5 8 5 11 16 16;ps 5 0 11 11 8 16", "Console de bois", "Timber Corbel", mur=True); meuble("croix_bois", "po 6.4 0 7 9.6 16 9;po 2 7 7 14 10 9", "Croisillon", "Timber Cross", mur=True)
# ------------------------------------------------------------------ les symboles peints
def bloc_(plan): return np.array([[q == "#" for q in l] for l in plan.split("|")])
CRANE = bloc_("...##########...|..############..|.##############.|.##############.|.##...####...##.|.##...####...##.|.##...####...##.|.######..######.|..#####..#####..|...##########...|....#.##.#.##...|....#.##.#.##...|.....#######....")
MARTEAU = bloc_("######......######|#######....#######|#######....#######|######.#..#.######|.##...####...##..|......####........|.....##..##.......|....##....##......|...##......##.....|..##........##....|.##..........##...|##............##..".replace("..|", "|") if 0 else "#####......#####|######....######|######....######|#####.#..#.#####|.##...####...##.|......####......|.....##..##.....|....##....##....|...##......##...|..##........##..|.##..........##.|##............##")
CHOPE = bloc_(".##########...|############..|############..|.##########...|.#.#.##.#.####|.#.#.##.#.#..#|.#.#.##.#.#..#|.#.#.##.#.#..#|.#.#.##.#.####|.#.#.##.#.##..|.##########...|.##########...")
PAIN = bloc_("....######....|..##########..|.##.###.###.##|##.###.###.###|#.###.###.####|##############|.############.|..##########..")
ANCRE = bloc_(".....###.....|.....#.#.....|.....###.....|......#......|...#######...|......#......|......#......|......#......|#.....#.....#|##....#....##|.##...#...##.|..###.#.###..|....#####....|......#......")
CERF = bloc_("#..#.........#..#|#..#..#...#..#..#|#..#..#...#..#..#|##.#..#...#..#.##|.###.##...##.###.|..####.....####..|...###.....###...|....###...###....|......#...#......|.....#######.....|....#########....|.....##.#.##.....|......#####......|......#####......|.......###.......|.......###.......")
EPEE = bloc_("#..........#|##........##|.##......##.|..##....##..|...##..##...|....####....|....####....|.#.##..##.#.|..##....##..|.###....###.|##.#....#.##|#..........#")
def poser(o, m, x, y, c, k=2):
    """Un dessin, agrandi k fois, centre en x, y."""
    q = np.kron(m, np.ones((k, k), bool)); h, w = q.shape; y0, x0 = int(y-h/2), int(x-w/2); s = o[y0:y0+h, x0:x0+w]; s[q, :3] = c; s[q, 3] = 255
def drap(name, W, HH, fond, sigle=None, bas="dechire", bande=None, fr="", en="", trait=ECRU, taille=2, sy=None):
    """Une grande tenture de W x HH blocs, coupee en carreaux ; le bas est dechire, avec deux pans clairs."""
    r = rng(name); w, h = W*32, HH*32; y, x = np.mgrid[0:h, 0:w]; o = np.zeros((h, w, 4)); n = np.kron(r.random((h//4, w//4)), np.ones((4, 4))); k = .92+.10*n+.05*r.random((h, w))+.07*np.sin(x/w*2*np.pi*(1.5*W)+.6); marge = 2
    dents = np.repeat(r.integers(0, 15, w//5+1), 5)[:w]+np.where(np.abs(x[0]-w/2) < w*.16, -4, 6 if bas == "dechire" else 0)*1; fin = h-3-np.maximum(0, dents); m = (x >= marge) & (x < w-marge) & (y < fin[None, :]) & (y >= 1); o[..., :3] = np.array(fond)*k[..., None]
    if bande: q = np.abs(x-w/2+.5) < w*bande; o[q, :3] = np.array(ECRU)*k[q][..., None]
    if bas == "dechire" and not bande: q = (y > h-30-10*(HH > 2)) & ((np.abs(x-w*.27) < w*.10) | (np.abs(x-w*.73) < w*.10)); o[q, :3] = np.array(ECRU)*k[q][..., None]*.97
    o[m, 3] = 255; e = m & ~(np.roll(m, 2, 1) & np.roll(m, -2, 1) & np.roll(m, -2, 0)); o[e, :3] *= .60; o[y < 5, :3] = np.array((92, 62, 42)); o[(y < 5) & (x >= 0), 3] = 255; o[(y == 4), :3] *= .7
    if sigle is not None: poser(o, np.roll(np.roll(np.pad(sigle, 1), 1, 0), 1, 1), w/2, sy or h*.40, np.array(fond)*.45, taille); poser(o, np.pad(sigle, 1), w/2, sy or h*.40, trait, taille)
    for i in range(W):
        for j in range(HH): add(f"{name}_{i}{j}", "panneau", (lambda q: lambda r_: q)(o[j*32:j*32+32, i*32:i*32+32].copy()), f"{fr} ({i+1}, {j+1})", f"{en} ({i+1}, {j+1})", "wool", .3, tool="hoe")
ROUEM = roue_(23, 8, 1.9, 2.4, 8, 3.2, .62); ROUEP = roue_(13, 4, 1.4, 1.2, 8, 2.3, .5)
drap("ban_roue", 2, 4, RUBIS, ROUEM, fr="Bannière à la roue", en="Wheel Banner"); drap("ban_rayee", 1, 3, RUBIS, None, bande=.20, fr="Bannière rayée", en="Striped Banner"); drap("ban_cerf", 2, 3, RUBIS, CERF, bas="droit", fr="Bannière au cerf", en="Stag Banner"); drap("ban_marteau", 2, 3, RUBIS, MARTEAU, bas="droit", fr="Bannière aux marteaux", en="Hammer Banner")
drap("ban_crane", 2, 3, RUBIS, CRANE, bas="droit", fr="Bannière au crâne", en="Skull Banner"); drap("ban_chope", 2, 2, RUBIS, CHOPE, bas="droit", fr="Bannière à la chope", en="Mug Banner", sy=30); drap("ban_pain", 1, 2, RUBIS, PAIN, bas="droit", fr="Bannière au pain", en="Bread Banner", taille=1, sy=28); drap("ban_ancre", 1, 2, RUBIS, ANCRE, bas="droit", fr="Bannière à l'ancre", en="Anchor Banner", taille=2, sy=30); drap("ban_petite", 1, 2, RUBIS, ROUEP, bas="droit", fr="Petite bannière à la roue", en="Small Wheel Banner", taille=2, sy=28)
drap("ban_epees", 2, 3, RUBIS, EPEE, bas="droit", fr="Bannière aux épées", en="Swords Banner")
def pavillon(name, W, HH, sigle, taille, fr, en):
    """Un pavillon noir qui claque au vent, bouts rouges dechires ; le mat est a gauche."""
    r = rng(name); w, h = W*32, HH*32; y, x = np.mgrid[0:h, 0:w]; o = np.zeros((h, w, 4)); o[..., :3] = np.array((38, 36, 46))*(.86+.30*np.kron(r.random((h//4, w//4)), np.ones((4, 4))))[..., None]; hb = np.where(x < w*.66, 0, (x-w*.66)*.30); d = np.kron(r.integers(0, 3, (h//8, 1)), np.ones((8, 1))).astype(int)*6
    m = (y > 3+hb*.4+x*.03) & (y < h-4-hb*.55) & (x < w-2-np.where((y//8) % 2 == 0, 0, 16)-d[:, :1]); o[m, 3] = 255; o[m & (x > w*.70), :3] = np.array((150, 24, 36))*(.8+.3*r.random((h, w)))[m & (x > w*.70)][..., None]; q = m & (x > w*.60) & (x <= w*.70) & (r.random((h, w)) < .5); o[q, :3] = (120, 22, 34); poser(o, sigle, w*.35, h*.48, ECRU, taille)
    if taille > 1:
        for s in (-1, 1):
            for t in range(-26, 27): a, b = int(w*.35+t), int(h*.48+20+s*t*.34); o[b-1:b+2, a, :3] = np.array(ECRU)*.94; o[b-1:b+2, a, 3] = 255
        poser(o, sigle, w*.35, h*.44, ECRU, taille)
    for i in range(W):
        for j in range(HH):
            n = f"{name}_{i}{j}"; q = o[j*32:j*32+32, i*32:i*32+32].copy(); E_ = []
            for k in range(4): z = 8+1.7*np.sin((i*4+k)*.72)*min(1, (i*4+k+1)/4); u0, u1 = k*4, k*4+4; E_.append({"from": [16-u1, 0, round(z-.35, 2)], "to": [16-u0, 16, round(z+.35, 2)], "faces": {"north": {"texture": "#t", "uv": [u0, 0, u1, 16]}, "south": {"texture": "#t", "uv": [u1, 0, u0, 16]}}})
            add(n, "draperie", None, f"{fr} ({i+1}, {j+1})", f"{en} ({i+1}, {j+1})", "wool", .3, tool="hoe", png={n: q}, tx={"t": ID+"block/ville/"+n, "particle": ID+"block/ville/"+n}, els=E_, bx=[[0, 0, 6, 16, 16, 10]], rendu="minecraft:cutout")
pavillon("pavillon", 4, 2, CRANE, 2, "Pavillon noir", "Black Flag"); pavillon("petit_pavillon", 2, 1, CRANE, 1, "Petit pavillon noir", "Small Black Flag")
# ------------------------------------------------------------------ roues, trophees, enseignes
meuble("grande_roue", grille(roue_(24, 8.6, 2, 2.4, 8, 3.2, .7), 12, 15.6, "pm"), "Grande roue de gouvernail", "Great Ship's Wheel", mur=True, bx=[[0, 0, 12, 16, 16, 16]]); meuble("roue_charrette", grille(roue_(16, 6.6, 2, 1.8, 8, 0, .6), 6, 9, "ps", 1.4, -3.2, 0), "Roue de charrette", "Cart Wheel", bx=[[0, 0, 6, 16, 16, 9]])
meuble("lustre_roue", ";".join(" ".join([q.split()[0]]+[q.split()[1], "6", q.split()[2], q.split()[4], "8.4", q.split()[5]]) for q in grille(roue_(24, 9, 2, 2, 8, 0, .6), 0, 1, "ps").split(";"))+";AC 7 8 7 9 32 9;"+";".join(f"AC {x-2} 8 {z-2} {x+2} 9 {z+2};VC {x-1.5} 9 {z-1.5} {x+1.5} 13 {z+1.5}" for x, z in ((8, -8), (8, 24), (-8, 8), (24, 8))), "Lustre en roue", "Wheel Chandelier", mur=True, lum=15)
meuble("trophee_cerf", "ps 3 2 14 13 13 16;"+grille(CERF, 10, 13, "BC", 1.7, -6.4, 0), "Trophée de cerf", "Stag Trophy", mur=True, bx=[[0, 0, 12, 16, 16, 16]]); meuble("bouclier_roue", "ru 2 2 14 14 14 15.6;"+grille(roue_(12, 4.6, 1.4, 1.2, 8, 1, .5), 12.6, 14, "OR", 1.3, .2, .2), "Bouclier à la roue", "Wheel Shield", mur=True)
def enseigne2(n, sig, fr, en): add("enseigne2_"+n, "enseigne", (lambda sig: lambda r: (lambda o: (poser(o, np.pad(sig, 1), 16, 17, ECRU, 1), o)[1])(planches2((108, 72, 44), 4)(r)))(sig), fr, en, "wood", .5, tool="axe")
enseigne2("roue", ROUEM, "Enseigne à la roue", "Wheel Sign"); enseigne2("chope", np.kron(CHOPE, np.ones((2, 2), bool))[:26, :28], "Enseigne à la chope", "Mug Sign"); enseigne2("pain", np.kron(PAIN, np.ones((2, 2), bool)), "Enseigne au pain", "Bread Sign"); enseigne2("marteau", MARTEAU, "Enseigne aux marteaux", "Hammer Sign"); enseigne2("ancre", np.kron(ANCRE, np.ones((2, 2), bool)), "Enseigne à l'ancre", "Anchor Sign"); enseigne2("cerf", CERF, "Enseigne au cerf", "Stag Sign")
def feuille_signe(r): o = np.zeros((26, 26), bool); y, x = np.mgrid[0:26, 0:26]; o |= ((x-13)/7.)**2+((y-11)/10.)**2 < 1; o &= ~((np.abs(x-13) < 1) & (y > 5)) & ~((np.abs(y-9-np.abs(x-13)*-.7) < .8) & (y > 4)) & ~((np.abs(y-15-np.abs(x-13)*-.7) < .8)); o |= (np.abs(x-13) < 1) & (y > 20); return o
enseigne2("herbe", feuille_signe(0), "Enseigne à la feuille", "Leaf Sign")
# ------------------------------------------------------------------ tonneaux, cageots, tables
def douves(h0, h1, r=6.4, dessus="pl"):   # un tonneau debout : trois paves croises pour la rondeur
    a, b, c, d = 8-r, 8+r, 8-r*.68, 8+r*.68; k = r*.92; e, f = 8-k, 8+k; H_ = h1-h0
    return f"pl {a} {h0} {c} {b} {h1} {d};pl {c} {h0} {a} {d} {h1} {b};pl {e+.6} {h0} {e+.6} {f-.6} {h1-.3} {f-.6};"+";".join(f"AC {a-.4} {y} {c-.3} {b+.4} {y+1.6} {d+.3};AC {c-.3} {y} {a-.4} {d+.3} {y+1.6} {b+.4}" for y in (h0+H_*.16, h0+H_*.70))+f";ps {c} {h1-.8} {c} {d} {h1+.1} {d}"
meuble("tonneau_fort", douves(0, 15), "Tonneau du fort", "Fort Barrel", bx=[[1.6, 0, 1.6, 14.4, 15, 14.4]])
def couche(cx, cy, r, z0, z1, m="pl"): c = r*.68; return f"{m} {cx-r} {cy-c} {z0} {cx+r} {cy+c} {z1};{m} {cx-c} {cy-r} {z0} {cx+c} {cy+r} {z1};{m} {cx-r*.88} {cy-r*.88} {z0+.1} {cx+r*.88} {cy+r*.88} {z1-.1};"+";".join(f"AC {cx-r-.4} {cy-c-.3} {z} {cx+r+.4} {cy+c+.3} {z+1.4};AC {cx-c-.3} {cy-r-.4} {z} {cx+c+.3} {cy+r+.4} {z+1.4}" for z in (z0+(z1-z0)*.14, z0+(z1-z0)*.74))
meuble("tonneau_couche", couche(8, 8.5, 6.6, 0, 16)+";ps 2 0 2 14 2.4 5;ps 2 0 11 14 2.4 14;OR 7.3 3 -1.6 8.7 4.6 0", "Tonneau couché", "Lying Barrel", bx=[[1, 0, 0, 15, 15, 16]])
meuble("tonneau_geant", couche(8, 8, 23, 0, 30)+";ps -10 -10 -.6 26 -6.6 0;ps -10 22.6 -.6 26 26 0;ps 6 -14 -.8 10 30 0;ps -14 6 -.8 30 10 0;OR 6.4 -9 -4 9.6 -6 -.6;OR 7 -11 -4 9 -9 -2.4", "Tonneau géant", "Giant Barrel", bx=[[0, 0, 0, 16, 16, 16]])
def cageot(n, spec, fr, en): meuble("cageot_"+n, "pl 1 0 1 15 1.4 15;"+";".join(f"pl 0 {y} 0 16 {y+3} 1.6;pl 0 {y} 14.4 16 {y+3} 16;pl 0 {y} 1.6 1.6 {y+3} 14.4;pl 14.4 {y} 1.6 16 {y+3} 14.4" for y in (1, 5.4))+";"+";".join(f"ps {x} 0 {z} {x+2} 9 {z+2}" for x in (-.2, 14.2) for z in (-.2, 14.2))+";"+spec, fr, en, bx=[[0, 0, 0, 16, 9, 16]])
rc = np.random.default_rng(5)
def tas(m, t, y=6, n=4, j=.5): return ";".join(f"{m[(i*3+k) % len(m)]} {1.9+i*12.2/n:.1f} {y+rc.uniform(0, 1.6):.1f} {1.9+k*12.2/n:.1f} {1.9+i*12.2/n+t:.1f} {y+t+rc.uniform(0, 1.2):.1f} {1.9+k*12.2/n+t:.1f}" for i in range(n) for k in range(n))
cageot("pommes", tas(["PO"], 2.8), "Cageot de pommes", "Crate of Apples"); cageot("courges", "CI 2 4 2 8.4 11 8.6;VM 4.6 11 4.8 5.8 13 6;CI 8.8 4 3 14.2 10 8.4;CI 3 4 9 8 10 14.2;CI 8.4 4 8.8 14.2 11.6 14.4;VM 10.8 11.6 11 12 13.6 12.2", "Cageot de courges", "Crate of Squashes"); cageot("raisin", tas(["RA"], 2.2, 6.4, 5), "Cageot de raisin", "Crate of Grapes"); cageot("legumes", tas(["VM", "CI", "VM", "PO"], 2.9), "Cageot de légumes", "Crate of Vegetables"); cageot("poissons", ";".join(f"PS {2+i*2.5:.1f} {6+i%2} 2 {4+i*2.5:.1f} {8+i%2} 14" for i in range(5)), "Cageot de poissons", "Crate of Fish"); cageot("pains", ";".join(f"PD {2+k*6.2} {6} {2+i*4} {7.6+k*6.2} {9+(i+k)%2} {5+i*4}" for i in range(3) for k in range(2)), "Cageot de pains", "Crate of Loaves")
meuble("caisse_fort", "pl 1 1 1 15 15 15;"+";".join(f"ps {a} 0 {b} {a+2.6} 16 {b+2.6}" for a in (0, 13.4) for b in (0, 13.4))+";"+";".join(f"ps 0 {y} 0 16 {y+2.6} 2;ps 0 {y} 14 16 {y+2.6} 16;ps 0 {y} 0 2 {y+2.6} 16;ps 14 {y} 0 16 {y+2.6} 16" for y in (0, 13.4)), "Caisse du fort", "Fort Crate", bx=[[0, 0, 0, 16, 16, 16]])
PIEDS = "po 1 0 1 4 {h} 4;po 12 0 1 15 {h} 4;po 1 0 12 4 {h} 15;po 12 0 12 15 {h} 15"
meuble("table_fort", "pl 0 12.6 0 16 16 16;ps .6 10.6 .6 15.4 12.6 15.4;po 5.4 0 5.4 10.6 10.6 10.6;po 3 0 3 13 1.6 13", "Table du fort", "Fort Table", bx=[[0, 12, 0, 16, 16, 16], [5, 0, 5, 11, 12, 11]]); meuble("table_carree", "pl 0 12.6 0 16 16 16;ps 1 10.8 1 15 12.6 15;"+PIEDS.format(h=11), "Table carrée", "Square Table", bx=[[0, 0, 0, 16, 16, 16]])
meuble("tabouret_fort", "pl 3 7 3 13 9.6 13;po 3.4 0 3.4 5.6 7 5.6;po 10.4 0 3.4 12.6 7 5.6;po 3.4 0 10.4 5.6 7 12.6;po 10.4 0 10.4 12.6 7 12.6", "Tabouret du fort", "Fort Stool", bx=[[3, 0, 3, 13, 9.6, 13]]); meuble("banc_fort", "pl 0 7 4 16 9.4 12;po 2 0 4.6 5 7 11.4;po 11 0 4.6 14 7 11.4", "Banc du fort", "Fort Bench", bx=[[0, 0, 4, 16, 9.4, 12]])
meuble("chaise_fort", "pl 2.4 7 2.4 13.6 9.4 13.6;po 2.4 0 2.4 4.8 7 4.8;po 11.2 0 2.4 13.6 7 4.8;po 2.4 0 11.2 4.8 21 13.6;po 11.2 0 11.2 13.6 21 13.6;pl 4.8 12 11.8 11.2 15 13;pl 4.8 17 11.8 11.2 20 13", "Chaise du fort", "Fort Chair", bx=[[2.4, 0, 2.4, 13.6, 9.4, 13.6], [2.4, 9.4, 11, 13.6, 16, 13.6]]); meuble("trone_capitaine", "ps 1.6 0 2 14.4 7 14.6;CL 2.4 7 2 13.6 9.4 12;ps 1 0 12 15 30 15.4;CL 3 9.4 11 13 27 12.4;ps 1 7 2 3.4 14 12;ps 12.6 7 2 15 14 12;OR 1 30 12 4 32 15;OR 12 30 12 15 32 15", "Fauteuil du capitaine", "Captain's Chair", bx=[[1, 0, 2, 15, 9.4, 15], [1, 9.4, 12, 15, 16, 15]])
meuble("comptoir_fort", "ps 0 0 3 16 13 16;pl 0 13 1 16 16 16;po 0 0 2 2.4 13 4;po 13.6 0 2 16 13 4;pl 3 2 2.4 13 11 3.4", "Comptoir du fort", "Fort Counter", bx=[[0, 0, 2, 16, 16, 16]]); meuble("comptoir_vitrine", "ps 0 0 3 16 7 16;pl 0 7 1 16 9 16;po 0 9 2 2 16 4;po 14 9 2 16 16 4;"+";".join(f"PD {2.4+i*4} 9 {5+j*5} {5.6+i*4} {11.4+(i+j)%2} {9+j*5}" for i in range(3) for j in range(2)), "Étal à pains", "Bread Counter", bx=[[0, 0, 2, 16, 12, 16]])
for s, x in (("g", 1), ("d", -1)):   # la grande table des cartes : deux moities
    q = lambda a, b: (a, b) if x > 0 else (16-b, 16-a); L_ = [("pl", 0, 13, 0, 16, 16, 16), ("ps", 0, 11, .6, 15, 13, 15.4), ("po", 11, 0, 1, 14.4, 11, 4.4), ("po", 11, 0, 11.6, 14.4, 11, 15), ("p", 0, 16, 1.6, 13, 16.3, 14.4), ("VM", 3, 16.3, 4, 8, 16.7, 8), ("y", 1, 16.3, 8.6, 6, 16.6, 12.6), ("ru", 6.4, 16.3, 9.4, 7.4, 17.6, 10.4), ("p", 13, 16, 3, 15.4, 18, 12), ("OR", 9, 16.3, 11, 10, 20, 12)]
    meuble("table_carte_"+s, ";".join(f"{m} {q(a, d)[0]} {b} {c} {q(a, d)[1]} {e} {f}" for m, a, b, c, d, e, f in L_), "Table des cartes ("+("gauche" if x > 0 else "droite")+")", "Map Table ("+("left" if x > 0 else "right")+")", bx=[[0, 0, 0, 16, 16, 16]])
meuble("lit_fort_tete", "ps 0 0 0 16 5 16;OL 1.4 5 7 14.6 9.4 14;CL 1 5 0 15 8.6 7.4;po 0 0 13.4 2.6 17 16;po 13.4 0 13.4 16 17 16;pl 2.6 5 14 13.4 15 15.6", "Lit du fort (tête)", "Fort Bed (Head)", "wool", bx=[[0, 0, 0, 16, 9, 16]]); meuble("lit_fort_pied", "ps 0 0 0 16 5 16;CL 1 5 2 15 8.6 16;po 0 0 0 2.6 12 2.6;po 13.4 0 0 16 12 2.6;pl 2.6 5 .6 13.4 10.6 2", "Lit du fort (pied)", "Fort Bed (Foot)", "wool", bx=[[0, 0, 0, 16, 9, 16]])
meuble("ratelier_lances", "ps 0 3 13 16 5 16;ps 0 12 13 16 14 16;"+";".join(f"pm {x} 0 12 {x+1.4} 24 13.4;AC {x-.6} 24 11.8 {x+2} 28 13.6;AC {x} 28 12 {x+1.4} 30.4 13.4" for x in (2, 7.3, 12.6)), "Râtelier de lances", "Spear Rack", bx=[[0, 0, 12, 16, 16, 16]]); meuble("etagere_casques", "ps 0 2 8 16 4 16;ps 0 13 8 16 15 16;"+";".join(f"AC {x} 4 9 {x+6} 9.4 15;OR {x-.4} 4 8.6 {x+6.4} 5.4 9.4;AC {x+2.2} 9.4 10 {x+3.8} 11 14" for x in (1.4, 8.6)), "Étagère de casques", "Helmet Shelf", mur=True)
meuble("ratelier_outils", "ps 0 11 14 16 13.6 16;"+";".join(f"pm {x} 1 13 {x+1.3} 13 14.3;{m} {x-1.6} 1 12.4 {x+2.9} 4 14.6" for x, m in ((2.4, "AC"), (7.3, "OR"), (12.2, "AC"))), "Râtelier d'outils", "Tool Rack", mur=True)
meuble("billot_hache", "pm 2 0 2 14 9 14;ps 1.6 7 1.6 14.4 9.4 14.4;po 7.2 9.4 7 8.8 20 8.6;AC 6.6 9 3 9.4 13 7.4", "Billot et sa hache", "Chopping Block", bx=[[2, 0, 2, 14, 9, 14]]); meuble("tas_bois", ";".join(f"{'pm' if (i+j) % 3 else 'ps'} {i*4+.2} {j*4+.1} {.4+(i*j)%2*.5} {i*4+3.9} {j*4+3.9} {15.6-(i+j)%2*.6}" for i in range(4) for j in range(4)), "Bûches empilées", "Stacked Logs", bx=[[0, 0, 0, 16, 16, 16]])
meuble("peau_tendue", "po 0 0 7 2 26 9;po 14 0 7 16 26 9;po -1 23 6.6 17 25.4 9.4;FO 3 5 7.4 13 22 8.6;FO 2 16 7.5 14 20 8.5;FO 2.4 6 7.5 13.6 9 8.5;CU 6 9 7.2 10 19 8.8", "Peau tendue", "Stretched Hide", bx=[[0, 0, 6, 16, 16, 10]])
meuble("wagonnet_or", "AC 1 3 0 15 5 16;AC 0 5 -1 16 13 1;AC 0 5 15 16 13 17;AC 0 5 1 2 13 15;AC 14 5 1 16 13 15;ps -.4 11.6 -1.4 16.4 13.4 17.4;"+tas(["OR", "rr", "OR"], 3.4, 9.4)+";"+";".join(f"noi {x} 0 {z} {x+1.6} 4 {z+4}".replace("noi", "NO") for x in (1, 13.4) for z in (1.6, 10.4)), "Wagonnet d'or", "Gold Mine Cart", bx=[[0, 0, 0, 16, 13, 16]])
def veine(r):
    o = roc2(ROC)(r)
    for _ in range(9):
        x, y = r.integers(0, 32, 2)
        for i in range(-3, 4):
            for j in range(-2, 3):
                if abs(i)*.8+abs(j) < 2.6+r.random(): k = 1.2 if j < 0 else .86; o[(y+j) % 32, (x+i) % 32, :3] = np.minimum(255, np.array((250, 190, 50))*k)
    return o
add("veine_or", "plein", veine, "Roc veiné d'or", "Gold-veined Rock", variantes=2)
# ------------------------------------------------------------------ le fort : canons, herse, chaines, ancre
meuble("canon", "NO 4.6 8 -12 11.4 14.8 14;NO 3.6 7.4 -15 12.4 15.4 -12;NO 3.8 7.6 6 12.2 15.2 9;NO 6 9.4 14 10 13.4 17;ps 2.4 3 0 5 9 16;ps 11 3 0 13.6 9 16;ps 2.4 2 4 13.6 6 14;"+";".join(f"po {x} 0 {z} {x+2} 5 {z+5}" for x in (.6, 13.4) for z in (1, 10)), "Canon du fort", "Fort Cannon", bx=[[2, 0, 0, 14, 14, 16]]); meuble("boulets", ";".join(f"NO {x} {y} {z} {x+4.6} {y+4.6} {z+4.6}" for x, y, z in ((1, 0, 1), (5.8, 0, 1), (10.6, 0, 1), (1, 0, 5.8), (5.8, 0, 5.8), (10.6, 0, 5.8), (1, 0, 10.6), (5.8, 0, 10.6), (10.6, 0, 10.6), (3.4, 4.4, 3.4), (8.2, 4.4, 3.4), (3.4, 4.4, 8.2), (8.2, 4.4, 8.2), (5.8, 8.8, 5.8))), "Boulets de canon", "Cannonballs", bx=[[1, 0, 1, 15, 9, 15]])
meuble("herse", "po 2 0 6 5 16 10;po 11 0 6 14 16 10;ps 0 3 7 16 5.4 9;ps 0 11 7 16 13.4 9;"+";".join(f"AC {x} {y} 5.4 {x+2} {y+2} 10.6" for x in (2.5, 11.5) for y in (3.2, 11.2)), "Herse", "Portcullis", bx=[[0, 0, 6, 16, 16, 10]]); meuble("herse_pointes", "po 2 6 6 5 16 10;po 11 6 6 14 16 10;ps 0 11 7 16 13.4 9;AC 2.6 2 7 4.4 6 9;AC 11.6 2 7 13.4 6 9;AC 3 0 7.4 4 2 8.6;AC 12 0 7.4 13 2 8.6", "Pointes de herse", "Portcullis Spikes", bx=[[0, 2, 6, 16, 16, 10]])
meuble("chaine_pont", ";".join(f"NO {6+(i%2)*.6} {y} {z} {10-(i%2)*.6} {y+4.6} {z+3.2}" for i, (y, z) in enumerate(((-1, -1), (2.6, 2.6), (6.2, 6.2), (9.8, 9.8), (13.4, 13.4)))), "Chaîne de pont-levis", "Drawbridge Chain", mur=True); meuble("grosse_chaine", ";".join(f"NO {5.4 if i%2 else 6.6} {i*4} {6.6 if i%2 else 5.4} {10.6 if i%2 else 9.4} {i*4+4.6} {9.4 if i%2 else 10.6}" for i in range(4)), "Grosse chaîne", "Heavy Chain", bx=[[5, 0, 5, 11, 16, 11]])
meuble("ancre_fer", grille(ANCRE, 6.6, 9.4, "AC", 2, -5, 0), "Ancre", "Anchor", bx=[[1, 0, 6, 15, 16, 10]], tool="pickaxe"); meuble("longue_vue_or", "po 6.6 0 6.6 9.4 9 9.4;po 3 0 7 13 1.6 9;po 7 0 3 9 1.6 13;OR 5 9 -6 11 15 6;OR 5.8 9.8 6 10.2 14.2 16;OR 6.6 10.6 16 9.4 13.4 22;ps 4.6 8.6 -8 11.4 15.4 -6;ps 4.7 8.7 3 11.3 15.3 5", "Longue-vue dorée", "Golden Spyglass", bx=[[4, 0, 2, 12, 15, 14]]); meuble("longue_vue_rempart", "po 6 0 6 10 6 10;OR 4 5 -14 12 13 2;OR 5 6 2 11 12 18;ps 3.4 4.4 -16 12.6 13.6 -13;OR 6 7 18 10 11 28;ps 3.6 4.6 0 12.4 13.4 2.6", "Grande longue-vue", "Great Spyglass", bx=[[4, 0, 0, 12, 13, 16]])
meuble("grande_lanterne", "fo -6 -16 -6 22 -8 22;OR -9 -8 -9 25 -4 25;ps -7 -4 -7 23 -1 23;VC -4 -1 -4 20 21 20;BZ 0 2 0 16 18 16;"+";".join(f"ps {x} -1 {z} {x+3} 21 {z+3}" for x in (-8, 6.5, 21) for z in (-8, 6.5, 21) if (x, z) != (6.5, 6.5))+";ps -8 9 -8 24 11 -6;ps -8 9 22 24 11 24;ps -8 9 -8 -6 11 24;ps 22 9 -8 24 11 24;OR -10 21 -10 26 25.6 26;OR -5 25.6 -5 21 29 21;ps 3 29 3 13 32 13", "Feu du phare", "Lighthouse Lamp", bx=[[0, 0, 0, 16, 16, 16]], lum=15)
# ------------------------------------------------------------------ cuisine, metiers, herboriste
meuble("marmite", "NO 2.6 2 2.6 13.4 10 13.4;NO 1.6 9 1.6 14.4 11 14.4;CI 3.4 10 3.4 12.6 11.4 12.6;NO 3 0 3 5 2 5;NO 11 0 3 13 2 5;NO 3 0 11 5 2 13;NO 11 0 11 13 2 13;pm 9 9 8 10.4 19 9.4", "Marmite", "Cooking Pot", bx=[[2, 0, 2, 14, 11, 14]], tool="pickaxe"); meuble("jambons", "ps 0 14 7 16 16 9;"+";".join(f"CO {x+1.4} 12 7.4 {x+2.2} 14 8.4;{m} {x} {y} 6 {x+3.6} 12 10" for x, m, y in ((1, "CU", 4), (6.2, "PO", 3), (11.4, "CU", 5))), "Jambons pendus", "Hanging Hams", mur=True); meuble("poeles_cuivre", "ps 0 14 8 16 16 10;"+";".join(f"NO {x+1.4} 9 8 {x+2.4} 14 9;CV {x} {y} 7 {x+4} {y+4.4} 10.4" for x, y in ((.6, 4.8), (6, 3.4), (11.4, 5))), "Poêles de cuivre", "Copper Pans", mur=True)
meuble("four_pain", "fo -4 0 0 20 6 16;fo -4 6 0 1 18 16;fo 15 6 0 20 18 16;fo -4 18 0 20 24 16;fo -2 24 2 18 28 16;NO 1 6 6 15 18 16;BZ 2 6.4 9 14 9 15;pm 3 6.6 7 13 8 9;PD 4 8 2 7 10 6;PD 9 8 2 12 10 6;fo 0 15 -.6 16 18 1", "Four à pain", "Bread Oven", "stone", bx=[[0, 0, 0, 16, 16, 16]], tool="pickaxe", lum=13); meuble("foyer_forge", "fo 0 0 0 16 11 16;NO 1.6 11 1.6 14.4 12 14.4;BZ 3 12 3 13 14 13;NO 4 13 9 7 15 12;NO 9 13 4 12 15.4 7;fo 0 11 0 16 14 1.6;fo 0 11 14.4 16 14 16;fo 0 11 0 1.6 14 16;fo 14.4 11 0 16 14 16", "Foyer de forge", "Forge Hearth", "stone", bx=[[0, 0, 0, 16, 14, 16]], tool="pickaxe", lum=14)
meuble("meule_grande", "ps 1 0 5 4 11 11;ps 12 0 5 15 11 11;AC 0 8 7.2 16 9.6 8.8;"+grille(roue_(12, 0, 0, 5.8, 1, 0, 0), 5.6, 10.4, "S", 1.2, .8, 2)+";AC 16 8.4 7.4 18 9.4 8.6;AC 17 3 7.4 18 9.4 8.6", "Grande meule", "Great Grindstone", bx=[[1, 0, 5, 15, 15, 11]], tool="pickaxe"); meuble("bac_charbon", "ps 0 0 0 16 9 2;ps 0 0 14 16 9 16;ps 0 0 2 2 9 14;ps 14 0 2 16 9 14;"+tas(["NO"], 3.2, 5.4), "Bac à charbon", "Coal Bin", bx=[[0, 0, 0, 16, 9, 16]]); meuble("lingots", ";".join(f"{m} {x} {y} {z} {x+6} {y+3} {z+3.6}" for x, y, z, m in ((1, 0, 2, "AC"), (8.4, 0, 2, "OR"), (1, 0, 7, "AC"), (8.4, 0, 7, "AC"), (4.6, 3, 4.4, "OR"))), "Lingots", "Ingots", bx=[[1, 0, 1, 15, 6, 12]], tool="pickaxe")
meuble("mortier", "S 4 0 4 12 2 12;S 3.4 2 3.4 12.6 7 12.6;VM 4.6 6 4.6 11.4 7.4 11.4;pm 8 6 6 9.6 13 7.6", "Mortier", "Mortar", bx=[[3, 0, 3, 13, 8, 13]], tool="pickaxe"); meuble("alambic", "CV 2 3 4 9 11 12;CV 3.6 11 6 7.4 14 10;CV 5 13 7.4 13 14.4 8.6;CV 12 6 7.4 13.4 14.4 8.6;R 10 0 5.6 15 6 10.4;VM 10.6 .4 6.2 14.4 3 9.8;NO 2.6 0 5 8.4 1 11;BZ 4 1 6.4 7 3 9.6", "Alambic", "Alembic", bx=[[2, 0, 4, 15, 14, 12]], tool="pickaxe", lum=6); meuble("bouquet_seche", "ps 0 14.6 7 16 16 9;"+";".join(f"CO {x+1} 12.6 7.4 {x+2} 14.6 8.6;{m} {x-.4} {y} 6 {x+3.4} 12.6 10;{m} {x+.4} {y-2} 6.8 {x+2.6} {y} 9.2" for x, m, y in ((1, "VM", 6), (5.4, "fg_", 5), (9.8, "RA", 6.4), (13, "VM", 5.4))), "Bouquets qui sèchent", "Drying Bunches", "grass", True)
meuble("tas_livres", "CL 2 0 3 13 2.6 11;OR 2 .6 2.8 13 2 3;VM 3 2.6 4 13.6 4.8 12;ps 1.6 4.8 3.4 12 7.4 11.4;p 2 5.2 3.2 11.6 7 3.4;CL 4 7.4 5 12.6 9.4 12", "Pile de vieux livres", "Old Book Pile", bx=[[2, 0, 3, 13, 9, 12]]); meuble("globe_fort", "ps 4 0 4 12 1.6 12;po 7 1.6 7 9 5 9;OR 1.4 9 7.2 3 13 8.8;OR 13 9 7.2 14.6 13 8.8;OR 3 5 7.2 13 6.4 8.8;u 3.6 6.4 4 12.4 15.6 12;u 4.4 7 3.2 11.6 15 12.8;VM 3.4 9 5 7 13 8;y 8 8 3 11.4 11 5;VM 5 15 6 9 15.9 10;OR 7.4 15.6 7.4 8.6 18 8.6", "Globe du cartographe", "Cartographer's Globe", bx=[[3, 0, 3, 13, 16, 13]])
meuble("chopes_biere", ";".join(f"pl {x} 0 {z} {x+4} 5 {z+4};BI {x+.5} 5 {z+.5} {x+3.5} 5.5 {z+3.5};w {x+.3} 5.4 {z+.3} {x+3.7} 6.6 {z+3.7};pl {x+4} 1 {z+1.2} {x+5.4} 4 {z+2.8}" for x, z in ((2, 2), (9, 6), (3, 10))), "Chopes de bière", "Beer Mugs", bx=[[2, 0, 2, 14, 6, 14]]); meuble("repas", "S 1 0 3 8 1 10;PD 2.4 1 4.4 6.6 3.6 8.6;pl 9.4 0 3 13.4 4.6 7;S 9 0 9 15 .9 15;CU 10 .9 10 14 3 14;VC 4.4 0 12 5.8 3.4 13.4", "Repas servi", "Served Meal", bx=[[1, 0, 2, 15, 4, 15]], lum=7)
meuble("bougies", "OR 4 0 4 12 1 12;ec 5 1 6 7 6 8;VC 5.6 6 6.6 6.4 7.6 7.4;ec 8.6 1 5 10.6 8.4 7;VC 9.2 8.4 5.6 10 10 6.4;ec 7.4 1 8.8 9.4 4.4 10.8;VC 8 4.4 9.4 8.8 6 10.2", "Bougies", "Candles", bx=[[4, 0, 4, 12, 8, 12]], lum=11); meuble("coffre_tresor", "ps 1 0 2 15 8 14;OR .6 7 1.6 15.4 9 14.4;"+tas(["OR"], 2.6, 7.4)+";ps 1 8 13 15 18 16;OR .8 16 12.8 15.2 18 16.2;"+";".join(f"OR {x} 0 1.6 {x+2} 8 2.2" for x in (2.6, 7, 11.4)), "Coffre au trésor", "Treasure Chest", bx=[[1, 0, 2, 15, 10, 15]])
meuble("pressoir", "po -6 0 6 -2 32 10;po 18 0 6 22 32 10;ps -8 27 5 24 32 11;AC 6.6 14 6.6 9.4 32 9.4;ps -4 0 -4 20 3 20;pl -1 3 -1 17 12 17;AC -1.6 5 -1.6 17.6 6.4 17.6;AC -1.6 9.6 -1.6 17.6 11 17.6;RA 1 11 1 15 13 15;ps 0 13 0 16 15.6 16;pm -6 22 7 22 24 9", "Pressoir", "Fruit Press", bx=[[0, 0, 0, 16, 16, 16]]); meuble("sechoir_poissons", "po 0 0 7 2 24 9;po 14 0 7 16 24 9;pm -1 21 7 17 23 9;pm -1 12 7 17 14 9;"+";".join(f"PS {2.6+i*2.9:.1f} {y} 7.2 {4.4+i*2.9:.1f} {y+6} 8.8" for i in range(4) for y in (15, 6)), "Séchoir à poissons", "Fish Drying Rack", bx=[[0, 0, 6, 16, 16, 10]])
meuble("panneau_avis", "po 0 0 9 2.4 16 12;po 13.6 0 9 16 16 12;pl 0 4 10 16 16 11.4;p 2 7 9.4 6 13 10;p 7 9 9.4 11 14.6 10;p 11.4 6 9.4 14.6 11 10;p 6.6 5 9.4 10 8.4 10;ps -1 16 7 17 18.6 14;tO -1.6 18.6 6 17.6 21 15", "Panneau d'avis", "Notice Board", bx=[[0, 0, 9, 16, 16, 12]]); meuble("barre_navire", "po 6 0 8 10 12 12;ps 4 0 6 12 2 14;"+grille(roue_(17, 5.4, 1.6, 1.6, 8, 2.8, .55), 5, 7.4, "pm", 1.3, -3, 3), "Barre de navire", "Ship's Helm", bx=[[3, 0, 5, 13, 16, 13]])
meuble("bidon_lait", "AC 4 0 4 12 9 12;AC 5.4 9 5.4 10.6 12 10.6;AC 4.8 12 4.8 11.2 13.6 11.2", "Bidon de lait", "Milk Can", bx=[[4, 0, 4, 12, 13, 12]], tool="pickaxe"); meuble("abreuvoir", "ps 0 0 2 16 9 4;ps 0 0 12 16 9 14;eau 0 5 4 16 7.6 12;ps 0 0 4 16 2 12", "Abreuvoir", "Trough", bx=[[0, 0, 2, 16, 9, 14]]); meuble("selle", "ps 1 0 5 3 9 11;ps 13 0 5 15 9 11;pm 0 9 6.4 16 11.4 9.6;CU 4 11.4 4 12 13.6 12;CU 4 6 3 12 12 4;CU 4 6 12 12 12 13;CU 4 13.6 4 6 16 12;CL 5 4 2.8 11 7 3.4", "Selle sur son tréteau", "Saddle Stand", bx=[[0, 0, 4, 16, 13, 12]])
# ------------------------------------------------------------------ jardinieres et plantes
def fleurs2(cs, r_=1):
    def f(r):
        o = np.zeros((32, 32, 4))
        for _ in range(46): x, y = int(r.integers(1, 30)), int(r.integers(10, 32)); c = np.array((92, 116, 40) if r.random() < .6 else (138, 150, 56))*(.7+.5*r.random()); o[y:y+3, x:x+2, :3] = c; o[y:y+3, x:x+2, 3] = 255
        for i in range(9): x, y = 1+i*3+int(r.integers(0, 3)), int(r.integers(2, 15)); c = np.array(cs[int(r.integers(len(cs)))]); o[y:y+5, x:x+5] = (*c*.82, 255); o[y+1:y+4, x+1:x+4] = (*c, 255); o[y, x] = o[y+4, x+4] = o[y, x+4] = o[y+4, x] = 0; o[y+2, x+2] = (255, 226, 110, 255)
        return o
    return f
FLA = ((226, 48, 40), (244, 122, 34), (250, 176, 48)); add("jardiniere_automne", "jardiniere", fleurs2(FLA), "Jardinière d'automne", "Autumn Window Box", "grass", .4, tool="axe"); add("tonneau_automne", "tonneau", fleurs2(FLA), "Tonneau fleuri d'automne", "Autumn Barrel Planter", "wood", .8, tool="axe")
def tiges(cs, n, hmin, hmax, w=2, tete=None, ht=0):
    """Des brins droits, epais, clairs d'un cote : l'herbe des images."""
    def f(r):
        o = np.zeros((32, 32, 4))
        for i in range(n):
            x = int(1+i*(29/n)+r.integers(0, 3)); h = int(r.integers(hmin, hmax)); c = np.array(cs[int(r.integers(len(cs)))], float); cou = int(r.integers(h//2, h)) if tete is None and r.random() < .5 else 99
            for j in range(h):
                y = 31-j; d = (1 if r.random() < .5 else 1) if j > cou else 0; k = .62+.55*j/h; xx = min(30, max(0, x+d))
                for q in range(w): o[y, min(31, xx+q)] = (*np.clip(c*k*(1.12 if q == 0 else .84), 0, 255), 255)
            if tete is not None and i % 2 == 0:
                for j in range(ht): y = max(0, 31-h-j+2); o[y, max(0, x-1):x+w+1] = (*np.array(tete)*(1.12 if j > ht-3 else .9), 255)
        return o
    return f
OLV = ((190, 180, 52), (160, 162, 48), (214, 190, 66), (130, 140, 44)); BLE = ((230, 180, 62), (206, 152, 46), (240, 204, 96))
for n, f, fr, en in (("touffe_olive", tiges(OLV, 9, 12, 26, 3), "Touffe d'herbe jaunie", "Yellowing Tuft"), ("touffe_olive_basse", tiges(OLV, 10, 6, 15, 3), "Petite touffe jaunie", "Low Yellowing Tuft"), ("touffe_or", tiges(BLE, 9, 14, 30, 3), "Touffe d'herbe d'or", "Golden Tuft"), ("massette_bas", tiges(OLV[:3], 8, 26, 32, 3), "Massettes (pied)", "Cattails (Base)"), ("massette", tiges(OLV[:3], 7, 14, 24, 2, (150, 82, 32), 8), "Massettes", "Cattails"), ("fleurs_corail", fleurs2(((250, 236, 226), (246, 150, 96), (250, 214, 190))), "Fleurs de corail", "Coral Blossoms"), ("fleurs_braise", fleurs2(FLA), "Fleurs de braise", "Ember Flowers")): add(n, "plante", f, fr, en, "grass", 0)
def pampres(cs, dens=1., long_=False):
    def f(r):
        o = np.zeros((32, 32, 4))
        for i in range(int(7*dens)+1):
            x = int(r.integers(1, 28)); y = 0 if long_ or r.random() < .7 else int(r.integers(0, 14)); fin = 32 if long_ else int(r.integers(14, 32))
            while y < fin: c = np.array(cs[int(r.integers(len(cs)))])*(.72+.42*r.random()); q = int(r.integers(3, 5)); a = max(0, min(28, x+int(r.integers(-2, 3)))); o[y:y+q, a:a+q] = (*np.minimum(255, c), 255); o[min(31, y+q-1), a:a+q, :3] *= .7; o[y, a:a+q, :3] = np.minimum(255, o[y, a:a+q, :3]*1.2); y += int(r.integers(2, 5))
        return o
    return f
LV = ((140, 142, 42), (170, 158, 46), (196, 168, 44), (112, 120, 38)); LO = ((236, 178, 26), (250, 204, 54), (208, 146, 20), (180, 150, 34)); add("lierre_dore", "panneau", pampres(LV, 1.6), "Lierre jauni", "Yellowed Ivy", "vine", .2, tool="hoe"); add("lierre_dore_long", "panneau", pampres(LV+LO[:1], 1.9, True), "Lierre jauni (long)", "Yellowed Ivy (Long)", "vine", .2, tool="hoe"); add("liane_or", "panneau", pampres(LO, 1.5, True), "Lianes d'or", "Golden Vines", "vine", .2, tool="hoe"); add("liane_or_bout", "panneau", pampres(LO, 1.2), "Bout de lianes d'or", "Golden Vine Tips", "vine", .2, tool="hoe")
def tapis_f(r):
    o = np.zeros((32, 32, 4))
    for _ in range(11): x, y = r.integers(3, 29, 2); feuille_pixel(o, r, np.array(FM[int(r.integers(4))])*(.85+.3*r.random()), int(x), int(y), 1+.5*r.random())
    return o
for i in (1, 2, 3): n = f"feuilles_tombees_{i}"; add(n, "draperie", None, f"Feuilles d'automne tombées ({i})", f"Fallen Autumn Leaves ({i})", "grass", .1, tool="hoe", png={n: tapis_f(rng(n))}, tx={"t": ID+"block/ville/"+n, "particle": ID+"block/ville/"+n}, els=[{"from": [0, .4, 0], "to": [16, .4, 16], "faces": {f: {"texture": "#t"} for f in ("up", "down")}}], bx=[[0, 0, 0, 16, 1, 16]], rendu="minecraft:cutout")
def fanion2(r):
    o = np.zeros((32, 32, 4)); y, x = np.mgrid[0:32, 0:32]; o[2:4, :] = (110, 78, 50, 255)
    for i, c in enumerate((RUBIS, ECRU, (236, 150, 40), RUBIS)): m = (y > 3) & (y < 19) & (np.abs(x-(i*8+3.5)) < 4-(y-4)*.27); o[m] = (*np.array(c), 255); o[m & (x > i*8+4), :3] *= .85
    return o
add("fanions_automne", "panneau", fanion2, "Fanions d'automne", "Autumn Bunting", "wool", .2, tool="hoe"); C["fanions_automne"]["milieu"] = True
def linge2(r):
    o = np.zeros((32, 32, 4)); o[1:3, :] = (150, 118, 80, 255)
    for x, w, h, c in ((2, 9, 20, ECRU), (12, 8, 24, RUBIS), (21, 9, 18, (236, 200, 150))): o[3:3+h, x:x+w] = (*np.array(c), 255); o[3:3+h, x+w-2:x+w, :3] *= .84; o[2+h, x:x+w, :3] *= .8
    return o
add("linge_automne", "panneau", linge2, "Linge qui sèche", "Drying Laundry", "wool", .2, tool="hoe"); C["linge_automne"]["milieu"] = True
meuble("rambarde_fort", "pm 0 12 6 16 15 10;pl 0 5 7 16 7.4 9;po 6 0 6 10 17 10", "Garde-corps du fort", "Fort Railing", bx=[[0, 0, 6, 16, 16, 10]])   # sert de repere : les vraies barrieres se relient seules
meuble("roue_eau_axe", "AC 6 6 0 10 10 16", "Axe de roue", "Wheel Axle", bx=[[6, 6, 0, 10, 10, 16]])
for n, fr, en in (("moyeu_voiles", "Moyeu de moulin à voiles", "Sail Mill Hub"), ("moyeu_roue", "Moyeu de roue à eau", "Water Wheel Hub")): add(n, "moulin", poutre2(SOMBRE), fr, en, "wood", 2, tool="axe")
