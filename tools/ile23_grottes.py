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
for g, s_, y_, fr_, en_ in (("roc_stalagmite", 1, 0, "Stalagmite de la mine", "Mine Stalagmite"), ("roc_stalactite", -1, 16, "Stalactite de la mine", "Mine Stalactite")):
    for i, l_ in enumerate((((8, 8, 4.4, 30), (3, 11.4, 2., 12), (13, 4.6, 1.9, 9)), ((6, 7, 3., 18), (11.4, 10, 2.8, 14), (12, 3, 1.5, 6)), ((8, 8, 5.6, 17), (3, 4, 2., 8), (13, 12.6, 1.7, 7)))):
        meuble(f"{g}_{'abc'[i]}", ";".join(q for a, b, r_, h_ in l_ for q in aiguille("g9", a, b, r_, s_*h_, y_)), fr_, en_, "stone", bx=[[4, 0, 4, 12, 16, 12]], hard=1., tool="pickaxe")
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
