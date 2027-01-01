"""Ce qu'on trouve dans le labyrinthe de grottes, sous la mine d'or : les aiguilles d'or, les concretions de la meme roche que les parois, les champignons qui luisent, les vieux os d'un monstre. Charge a la fin de ile23_vie.py."""
def aiguille_t(P, k=0.):
    """Les pans d'un cristal d'or : de longues bandes qui montent, chacune d'un ton, un reflet en travers, les aretes vives."""
    P = np.array(P, float)
    def f(r):
        L = 32; o = np.zeros((L, L, 4)); o[..., 3] = 255; x = 0; y = np.arange(L)
        while x < L:
            w = int(r.integers(3, 7)); t = r.uniform(.44, .80)+k; c = t+.10*np.sin(y/L*6.28+r.uniform(0, 6))+.05*(r.random(L)-.5); j = int(r.integers(0, L)); c[(y-j) % L < 3] += .16
            for i in range(x, min(L, x+w)): q = np.clip(c+(.16 if i == x else -.14 if i == x+w-1 else 0), 0, 1); o[:, i, :3] = np.stack([np.interp(q, np.linspace(0, 1, len(P)), P[:, a]) for a in range(3)], -1)
            x += w
        return np.clip(o, 0, 255)
    return f
add("or_aiguille", "texture", aiguille_t(OR_POLI), "", ""); add("or_aiguille_clair", "texture", aiguille_t(OR_POLI, .16), "", "")
MAT.update(a9="@or_aiguille", A9="@or_aiguille_clair", g9="@roc_gris", G9="@roc_gris"); BRILLE |= {"A9", "a9"}
G_ = {"a": aiguille("a9", 8, 8, 3.2, 30)+aiguille("a9", 3.4, 5, 2., 17, 0, "z 22.5")+aiguille("a9", 12.6, 10.4, 2.2, 20, 0, "z -22.5")+aiguille("a9", 11.6, 3.6, 1.5, 11)+aiguille("a9", 4.2, 12.4, 1.6, 12),
      "b": aiguille("a9", 6, 8, 2.5, 20, 0, "z 22.5")+aiguille("a9", 10.4, 7, 2.6, 24, 0, "z -22.5")+aiguille("a9", 8, 11.6, 2., 14, 0, "x 22.5")+aiguille("a9", 8, 4, 1.6, 10, 0, "x -22.5"),
      "c": aiguille("a9", 5, 6, 1.9, 10)+aiguille("a9", 10.4, 9, 2.2, 13, 0, "z -22.5")+aiguille("a9", 6, 12, 1.4, 7)+aiguille("a9", 12, 4, 1.3, 6)+aiguille("a9", 3, 10, 1., 5),
      "pend": aiguille("a9", 8, 8, 2.8, -27, 16)+aiguille("a9", 4, 5, 1.7, -14, 16)+aiguille("a9", 12, 10, 2., -18, 16)+aiguille("a9", 5, 12, 1.4, -10, 16)}
for g, fr_, en_, bx in (("a", "Grandes aiguilles d'or", "Great Gold Spires", [[3, 0, 3, 13, 16, 13]]), ("b", "Aiguilles d'or", "Gold Spires", [[3, 0, 3, 13, 15, 13]]), ("c", "Pousses d'or", "Gold Shards", [[2, 0, 2, 14, 7, 14]]), ("pend", "Aiguilles d'or pendantes", "Hanging Gold Spires", [[4, 0, 4, 12, 16, 12]])): meuble(f"aiguilles_or_{g}", ";".join(G_[g]), fr_, en_, "glass", bx=bx, hard=.6, lum=9, tool="pickaxe")
MAT.update(r9="@roc_gris")
for g, bas_, fr_, en_ in (("roc_stalagmite", True, "Stalagmite de la mine", "Mine Stalagmite"), ("roc_stalactite", False, "Stalactite de la mine", "Mine Stalactite")):   # des fuseaux de pierres a facettes, de plus en plus fins : plus un cube (client/Vegetation.java, « cailloux »)
    for i, l_ in enumerate((((8, 8, 4.6, 30), (3, 11.6, 2.2, 12), (13, 4.4, 2., 9)), ((6, 7, 3.2, 20), (11.6, 10, 2.9, 15), (12, 3, 1.6, 7)), ((8, 8, 5.6, 18), (3, 4, 2.2, 9), (13, 12.8, 1.9, 8)))):
        n, r_ = f"{g}_{'abc'[i]}", rng("st"+g+str(i)); L = []
        for x, z, r, h in l_:
            y = -1.
            for a, b, k in ((0, .46, 1.08), (.30, .44, .74), (.58, .44, .44)):   # trois pierres l'une dans l'autre
                t, e = a*h, b*h; L.append(["r9", x+r_.uniform(-.12, .12)*r, y+t if bas_ else 16-y-t-e, z+r_.uniform(-.12, .12)*r, r*k, e, r*k*r_.uniform(.88, 1.1)])
        meuble(n, "r9 7 0 7 9 1 9" if bas_ else "r9 7 15 7 9 16 9", fr_, en_, "stone", bx=[[4, 0, 4, 12, 16, 12]], hard=1., tool="pickaxe"); C[n]["cailloux"] = [[q[0]]+[round(float(v), 2) for v in q[1:]] for q in L]
# les champignons qui luisent : turquoise, des points plus clairs
def lueur_t(c, pois, n=.07):
    def f(r):
        b = .6*dou(r, 8)+.4*dou(r, 4); o = im2(c, .80+.36*b); q = .55*r.random((32, 32))+.45*dou(r, 4); o[q > np.quantile(q, 1-n), :3] = pois; return np.clip(o, 0, 255)
    return f
add("lueur_mat", "texture", lueur_t((58, 188, 182), (206, 255, 240)), "", ""); add("lueur_pied", "texture", lueur_t((190, 214, 196), (226, 246, 226), .05), "", ""); MAT.update(c9="@lueur_mat", p9="@lueur_pied"); BRILLE |= {"c9"}
chp_ = lambda *a, **k: champi(*a, m="c9", pois=False, **k).replace("CB ", "p9 ")
meuble("champignons_lueur", ";".join((chp_(5, 5, 8, 4.2), chp_(11.6, 10.4, 5, 3.2), chp_(4.4, 12.4, 3, 2.1), chp_(12.4, 4, 3.4, 1.9))), "Champignons luisants", "Glowing Mushrooms", "grass", bx=[[2, 0, 2, 14, 10, 14]], tool="axe", hard=.2, lum=9)
meuble("grand_champignon_lueur", chp_(8, 8, 17, 9.4, pied=2.4)+";"+chp_(2.6, 12.6, 6, 2.6), "Grand champignon luisant", "Great Glowing Mushroom", "grass", bx=[[4, 0, 4, 12, 16, 12]], tool="axe", hard=.3, lum=11)
add("chapeau_lueur", "cube", lueur_t((50, 176, 172), (196, 255, 236), .10), "Chapeau luisant", "Glowing Cap", "grass", .4, light=12, tool="axe"); add("pied_lueur", "cube", lueur_t((196, 212, 190), (226, 240, 220), .04), "Pied de champignon luisant", "Glowing Mushroom Stem", "wood", .6, light=3, tool="axe")
# les os du monstre : un vieil ivoire, fendu, taché de terre
def os_t(r):
    b = .6*dou(r, 8)+.4*dou(r, 4); o = im2((214, 200, 168), .78+.34*b); q = .5*r.random((32, 32))+.5*dou(r, 8); m = q < np.quantile(q, .12); o[m, :3] = o[m, :3]*np.array((.74, .66, .56))
    for _ in range(3):   # des fentes dans le sens de l'os
        x, y, l = r.integers(0, 32), r.integers(0, 32), r.integers(6, 15)
        for j in range(l): o[(y+j) % 32, (x+int(1.2*np.sin(j*.7))) % 32, :3] *= .70
    return np.clip(o, 0, 255)
add("os_ancien", "cube", os_t, "Os ancien", "Ancient Bone", "stone", 1.4)
# ------------------------------------------------------------------ le monstre endormi : un grand squelette, en morceaux de trois blocs (tete vers le nord)
add("os_clair", "texture", lambda r: os_t(r)*np.array((1.10, 1.10, 1.14, 1.)).clip(0, 255) if 0 else np.clip(os_t(r)*np.array((1.1, 1.1, 1.14, 1.)), 0, 255), "", ""); add("os_creux", "texture", lambda r: np.clip(im2((44, 36, 32), .8+.4*dou(r, 4)), 0, 255), "", ""); MAT.update(o9="@os_ancien", O9="@os_clair", n9="@os_creux")
def seg_(m, a, b, ep, w0, w1, axe="z", plus=1.6):
    """Un baton de a vers b (dans le plan qui coupe l'axe), d'epaisseur ep, de w0 a w1 le long de l'axe. Le jeu ne tourne que par quarts de 90 : on prend le plus proche."""
    a, b = np.array(a, float), np.array(b, float); d = b-a; L = np.hypot(*d)+plus; f = (np.degrees(np.arctan2(d[1], d[0]))+90) % 180-90; c = (a+b)/2; O = np.array((8., 10.)); k = c-O; T_ = []
    for t, deb in [(t, False) for t in (-45., -22.5, 0., 22.5, 45.)]+[(t, True) for t in (-45., -22.5, 0., 22.5, 45.)]:
        g = t+(90 if deb else 0); e = abs((f-g+90) % 180-90); r = np.radians(-t); c0 = O+np.array((k[0]*np.cos(r)-k[1]*np.sin(r), k[0]*np.sin(r)+k[1]*np.cos(r))); u, v = (ep/2, L/2) if deb else (L/2, ep/2); B = (c0[0]-u, c0[1]-v, c0[0]+u, c0[1]+v)
        if min(B) >= -16 and max(B) <= 32: T_.append((e, t, B))
    e, t, B = min(T_, default=(99, 0, None), key=lambda q: q[0])
    if e > 14 and np.hypot(*(b-a)) > 2.4: m_ = (a+b)/2; return seg_(m, a, m_, ep, w0, w1, axe, plus)+";"+seg_(m, m_, b, ep, w0, w1, axe, plus)   # trop loin du pivot : on coupe en deux
    assert B is not None, (a, b); rot = f" {axe} {t if axe == 'z' else -t}" if t else ""
    return f"{m} {B[0]:.2f} {B[1]:.2f} {w0} {B[2]:.2f} {B[3]:.2f} {w1}{rot}" if axe == "z" else f"{m} {w0} {B[1]:.2f} {B[0]:.2f} {w1} {B[3]:.2f} {B[2]:.2f}{rot}"
def cote_(P, bx, by, e0, e1):   # P : la cote, en seiziemes, depuis l'axe du dos et le sol ; bx, by : le bloc qui la porte
    n = len(P)-1; o = []
    for i in range(n): a, b = [(p[0]+8-16*bx, p[1]-16*by) for p in P[i:i+2]]; e = e0+(e1-e0)*i/max(1, n-1); o += [seg_("o9", a, b, e, round(8-e*.62, 2), round(8+e*.62, 2)), seg_("O9", a, b, e*.5, round(8-e*.75, 2), round(8+e*.75, 2), plus=.2)]
    return ";".join(o)
OS_ = lambda n, spec, fr, bx: meuble(n, spec, fr, "Ancient Bone Piece", "stone", True, bx=bx, hard=1.2, tool="pickaxe")
OS_("monstre_cote_haut", cote_([(3, 85), (13, 86), (24, 81), (34, 72)], 1, 4, 6.4, 5.8), "Côte de monstre", [[4, 2, 5, 12, 14, 11]])
OS_("monstre_cote_milieu", cote_([(34, 72), (41.4, 61), (46, 48), (49, 36)], 2, 3, 5.8, 5.), "Côte de monstre (le milieu)", [[4, 0, 5, 12, 16, 11]])
OS_("monstre_cote_bas", cote_([(49, 36), (50, 24), (47, 13), (41.6, 4.6), (34, 2)], 2, 1, 5., 3.4), "Côte de monstre (le bas)", [[6, 0, 5, 14, 16, 11]])
OS_("monstre_cote_brisee", cote_([(3, 85), (13, 86), (24, 81), (33, 73)], 1, 4, 6.4, 5.4), "Côte de monstre brisée", [[4, 2, 5, 12, 14, 11]])
OS_("monstre_vertebre", ";".join(["o9 3.6 2 2 12.4 11 14", "O9 2.6 1 0 13.4 12 2.6", "O9 2.6 1 13.4 13.4 12 16", "o9 -2 6 5 18 8.6 10", "O9 -3.4 5.4 5.6 -1 9.2 9.4", "O9 17 5.4 5.6 19.4 9.2 9.4", seg_("o9", (9, 10), (14, 23), 5.4, 6.6, 9.4, "x"), seg_("O9", (13, 20), (16, 28), 3.4, 6.9, 9.1, "x"), "o9 5 -1 4 11 3 12"]), "Vertèbre de monstre", [[3, 1, 0, 13, 13, 16]])
OS_("monstre_vertebre_pente", ";".join([seg_("o9", (-1, 17), (17, -1), 8, 4, 12, "x", 0), *[seg_("O9", (x-1.5, 16-x+1.5), (x+1.5, 16-x-1.5), 10.4, 3, 13, "x", -1) for x in (1, 8.2, 15.4)], seg_("o9", (9, 12), (18, 21), 4, 6.8, 9.2, "x"), "o9 0 5 6 16 7.4 10"]), "Vertèbre de monstre (en pente)", [[3, 1, 1, 13, 13, 15]])
OS_("monstre_queue_a", "o9 4.4 0 1.6 11.6 7 14.4;O9 3.6 0 0 12.4 8 2;O9 3.6 0 14 12.4 8 16;o9 7 7 5 9 12 10;o9 1 2.6 6 15 4.6 10", "Queue de monstre", [[4, 0, 0, 12, 8, 16]]); OS_("monstre_queue_b", "o9 5.4 0 1.6 10.6 4.8 8;O9 4.8 0 0 11.2 5.4 1.8;O9 5 0 7.4 11 5 9;o9 6 0 9 10 3.8 15;O9 5.6 0 14.4 10.4 4.2 16", "Bout de queue de monstre", [[5, 0, 0, 11, 5, 16]])
dents_ = lambda y0, y1, zs, u, s: ";".join(f"O9 {u+a-e:.2f} {min(p, q):.2f} {z-e:.2f} {u+a+e:.2f} {max(p, q):.2f} {z+e:.2f}" for z in zs for a, e, p, q in ((0, 1.7, y0, y0+(y1-y0)*.5), (.2*s, 1.15, y0+(y1-y0)*.4, y0+(y1-y0)*.78), (.4*s, .6, y0+(y1-y0)*.7, y1)))
CR_ = ["o9 -6 2 5 22 24 28", "o9 -2 22 8 18 29 27", "O9 1 28 6 15 30.6 25", "O9 6.4 30 2 9.6 32 30", "o9 -2 4 26 18 19 31.6", "o9 1 6 -16 15 21 8", "O9 4 19.6 -16 12 24.6 10", "n9 -8 7 -5 2 19.4 7", "n9 14 7 -5 24 19.4 7"]
for s in (-1, 1): X_ = lambda a, b: sorted((8+s*a, 8+s*b)); CR_ += ["{} {} {} {} {} {} {}".format(m, X_(a, b)[0], y0, z0, X_(a, b)[1], y1, z1) for m, a, b, y0, y1, z0, z1 in (("O9", 7, 18, 19, 25, -7, 8), ("o9", 12, 19, 22, 27, 2, 14), ("O9", 15, 20, 1, 7, -9, 24), ("o9", 14, 19, 5, 21, 5, 9), ("O9", 7, 16, 2, 8, -9, -4), ("o9", 12, 19, -12, 6, 14, 24), ("O9", 13, 18, -16, -9, -16, 22), ("o9", 5, 9, 3, 20, -9, -4))]
OS_("monstre_crane", ";".join(CR_), "Crâne de monstre", [[0, 0, 0, 16, 16, 16]])
MU_ = ["o9 -3 3 4 19 17 32", "o9 -1.4 3 -9 17.4 13.4 6", "O9 .6 2 -15 15.4 10 -7", "O9 4 16 2 12 20 32", "O9 5.4 12.6 -9 10.6 16.4 4", "n9 1 9.6 -13 5 11.4 -7.6", "n9 11 9.6 -13 15 11.4 -7.6", "o9 1 -16 -15 15 -10.6 -8", "O9 -3.6 -16 -10 2 -10 4", "O9 14 -16 -10 19.6 -10 4", "o9 -5 -16 2 1 -9.4 32", "o9 15 -16 2 21 -9.4 32"]
MU_ += [dents_(3.4, -6.4, (-12, -6, 0, 6.6, 13.4, 20, 27), -1+(1.6 if 0 else 0), -1), dents_(3.4, -6.4, (-12, -6, 0, 6.6, 13.4, 20, 27), 17, 1), dents_(-10.6, -2.6, (-9, -3, 3.4, 10, 16.8, 23.6), -1.6, -1), dents_(-10.6, -2.6, (-9, -3, 3.4, 10, 16.8, 23.6), 17.6, 1), dents_(3, -4.6, (-13,), 4.4, -1), dents_(3, -4.6, (-13,), 11.6, 1)]
OS_("monstre_gueule", ";".join(MU_), "Gueule de monstre", [[0, 0, 0, 16, 16, 16]])
