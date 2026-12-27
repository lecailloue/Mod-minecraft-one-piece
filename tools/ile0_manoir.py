"""Les blocs du manoir : etoffes, meubles, tapisseries et grande carte. Charge par ile0_blocs.py (qui fournit add, meuble, img...)."""
def tissu(c): return lambda r: img(c, .9+.07*((X+Y) % 2)+.1*r.random((16, 16))+.04*soft(r, 4))
def dallage(r): o = img((240, 230, 210), .95+.05*soft(r, 4)+.03*r.random((16, 16))); o[(Y == 15) | (X == 15), :3] *= .88; return o
def parquet(r):
    t = np.array([.92, 1, .96, 1.05])[Y//4]*(.95+.08*np.repeat(r.random((16, 4)), 4, 1)); t[Y % 4 == 3] *= .8; t[(X == 5) & (Y//4 % 2 == 0) | (X == 12) & (Y//4 % 2 == 1)] *= .82; return img((190, 134, 82), t)
def fleurs_lilas(r): o = np.zeros((16, 16, 4)); cs = np.array([(176, 136, 222), (206, 176, 238), (142, 100, 196), (104, 140, 78)]); o[..., :3] = cs[(r.random((16, 16))*4).astype(int)]; o[..., 3] = 255*(r.random((16, 16)) > .16); return o
def flamme(r): o = img((255, 214, 110), 1); o[Y > 9, :3] = (255, 160, 50); o[(X > 5) & (X < 10), :3] = (255, 244, 200); return o
add("etoffe_violette", "plein", tissu((108, 70, 156)), "Étoffe violette", "Violet Cloth", "wool", .8, tool="hoe"); add("dallage_clair", "plein", dallage, "Dallage clair", "Pale Floor Tiles"); add("parquet", "plein", parquet, "Parquet", "Parquet", "wood", 2, tool="axe")
add("etoffe_lilas", "plein", tissu((184, 156, 208)), "Étoffe lilas", "Lilac Cloth", "wool", .8, tool="hoe"); add("etoffe_creme", "plein", tissu((240, 232, 216)), "Étoffe crème", "Cream Cloth", "wool", .8, tool="hoe")
for n, f in (("fleurs_lilas", fleurs_lilas), ("flamme", flamme)): add(n, "texture", f, "", "")
for n, k, fr, en in (("violet", "F", "violet", "Violet"), ("creme", "W", "crème", "Cream"), ("lilas", "E", "lilas", "Lilac")): meuble("tapis_"+n, f"{k} 0 0 0 16 1 16", f"Tapis {fr}", f"{en} Rug", "wool", bx=[[0, 0, 0, 16, 1, 16]], tool="hoe", hard=.2)
for suf, extra, f2, e2 in (("a", ";W 0 10 3 3.5 13 11;F 4 10 9 11 16 11.5", " (bout)", " (End)"), ("m", "", " (milieu)", " (Middle)"), ("b", ";W 12.5 10 3 16 13 11;F 5 10 9 12 16 11.5", " (autre bout)", " (Other End)")): meuble("canape_manoir_"+suf, "f 0 1 4 16 3 16;W 0 3 3 16 6.5 16;W .2 6.5 2.6 15.8 10 13;W 0 10 11 16 18 16"+extra, "Canapé du manoir"+f2, "Manor Sofa"+e2, "wool", bx=[[0, 0, 3, 16, 10, 16], [0, 10, 11, 16, 16, 16]])
meuble("fauteuil_manoir", "f 1 1 3 15 3 16;W 1 3 2.6 15 6.5 16;W 3.5 6.5 2 12.5 9.5 12;W 1 6.5 11 15 19 16;W 1 6.5 2.4 4 13 11;W 12 6.5 2.4 15 13 11;F 4.5 9.5 8.5 11.5 15.5 11.2", "Fauteuil du manoir", "Manor Armchair", "wool", bx=[[1, 0, 2, 15, 9, 16], [1, 9, 11, 15, 16, 16]])
meuble("pouf_violet", "f 2 4 2 14 6 14;"+PIED4.format(m="f", h=4)+";F 1.6 6 1.6 14.4 9 14.4", "Repose-pieds violet", "Violet Footstool", "wool", bx=[[2, 0, 2, 14, 9, 14]])
meuble("chaise_manoir", "f 3 6 3 13 8 13;F 3.4 8 3.2 12.6 9.6 11;f 3 0 3 5 6 5;f 11 0 3 13 6 5;f 3 0 11 5 25 13;f 11 0 11 13 25 13;f 5 23 11.3 11 25.4 12.7;f 5 9 11.3 11 11 12.7;E 5 11 11 11 23 12.6", "Chaise du manoir", "Manor Chair", bx=[[3, 0, 3, 13, 9, 13], [3, 9, 11, 13, 16, 13]])
meuble("banc_manoir", "f 0 1 2 16 7 14;s 1 2 1.6 15 6 2;W 0 7 1.6 16 10 14.4", "Banc capitonné", "Padded Bench", "wool", bx=[[0, 0, 2, 16, 10, 14]])
meuble("tabouret_manoir", "f 3 0 3 13 9 13;s 4 1 2.7 12 8 3;W 2.6 9 2.6 13.4 12 13.4", "Tabouret capitonné", "Padded Stool", bx=[[3, 0, 3, 13, 12, 13]])
def plis(y0, y1): return ";".join(f"F {i*4} {y0} {13.6+(i%2)*.9:.1f} {i*4+4} {y1} {15.4+(i%2)*.5:.1f}" for i in range(4))
meuble("rideau_violet", plis(0, 16), "Rideau violet", "Violet Curtain", "wool", True, tool="hoe", hard=.3); meuble("rideau_violet_haut", plis(0, 14)+";f -1 13.6 12.6 17 15 14;F 0 10.5 12.8 16 14 13.6", "Haut de rideau violet", "Violet Curtain Top", "wool", True, tool="hoe", hard=.3)
meuble("grande_table", "f 0 13 0 16 15.6 16;b 0 11 1 16 13 2;f 5 0 9 11 13 16;f 3 0 7 13 1.5 16;W 0 15.6 9 16 16 16;E 0 15.7 11 16 16.2 16", "Grande table", "Banquet Table", bx=[[0, 13, 0, 16, 16, 16], [5, 0, 9, 11, 13, 16]])
meuble("ilot", "f 0 0 2 16 13 16;s 1 2 1.6 7.6 11.5 2;s 8.4 2 1.6 15 11.5 2;f 2.4 3.4 1.3 6.2 10 1.7;f 9.8 3.4 1.3 13.6 10 1.7;o 6.6 6 1.1 7.2 8 1.7;o 8.8 6 1.1 9.4 8 1.7;Q 0 13 .6 16 16 16", "Îlot de cuisine", "Kitchen Island", bx=[[0, 0, 1, 16, 16, 16]])
for suf, x, fr, en in (("g", 11, "gauche", "Left"), ("d", 0, "droite", "Right")): meuble("ilot_bout_"+suf, f"f {0 if x else 4.8} 0 2 {11.2 if x else 16} 13 16;s {1 if x else 6} 2 1.6 {10 if x else 15} 11.5 2;Q {x} 0 .4 {x+5} 13 16;Q {x} 0 0 {x+5} 2 16;Q 0 13 0 16 16 16", f"Bout d'îlot ({fr})", f"Kitchen Island End ({en})", bx=[[0, 0, 0, 16, 16, 16]])
meuble("casseroles", "m 7.6 14 7.6 8.4 16 8.4;f 0 11 3 16 14 5;f 0 11 11 16 14 13;f 2 11.5 5 4 13.5 11;f 12 11.5 5 14 13.5 11;m 3.7 6 3.7 4.3 11 4.3;Z 1.6 1 1.6 6.4 5.6 6.4;m 11.7 7 3.7 12.3 11 4.3;Z 10 3 2 14 6.6 6;m 3.7 7 11.7 4.3 11 12.3;Z 2 2.6 10 6 6.6 14;m 11.7 5 11.7 12.3 11 12.3;Z 9.6 0 9.6 14.4 5 14.4", "Casseroles suspendues", "Hanging Pots", "stone", True)
meuble("coupe_fruits", "b 1 0 3 15 2.5 13;b 0 1.5 2 16 3 3;b 0 1.5 13 16 3 14;r 2 2.5 4 5.5 6 7.5;y 6 2.5 4 9.5 5.6 7.5;r 10 2.5 4.6 13.5 6 8;O 2.4 2.5 8.6 6 5.8 12;r 6.6 2.5 8.4 10 6.2 12;y 10.6 2.5 9 14 5.4 12.4;g 5 5.6 6 8 8 9", "Corbeille de fruits", "Fruit Basket", bx=[[0, 0, 2, 16, 6, 14]])
meuble("vase_lilas", "Q 4 0 4 12 6 12;Q 3.4 5 3.4 12.6 7 12.6;d 4.6 6.4 4.6 11.4 7.2 11.4;v 4 7 4 12 10 12;A 2 9 3 9 15 10;A 7 10 6 14 16 13;A 5 13 5 11 19 11;A 8 8 1.6 13 13 6;A 2.4 8 9 7 13 14", "Vase de lilas", "Lilac Vase", "grass", bx=[[3, 0, 3, 13, 15, 13]], tool="hoe")
meuble("arbuste_manoir", "Q 3 0 3 13 9 13;Q 2.4 7.6 2.4 13.6 9.6 13.6;d 4 9 4 12 9.8 12;b 7 9 7 9 20 9;v 3 15 3 13 27 13;v 5 25 5 12 32 12;v 1 18 5 5 25 11;v 11 17 4 15 24 10;v 5 18 11 11 25 15", "Arbuste en bac", "Potted Tree", "grass", bx=[[3, 0, 3, 13, 16, 13]])
meuble("applique", "I 6.4 2 14.6 9.6 9 16;o 7.2 5 11 8.8 6.4 14.6;o 6 6 9 10 7.2 13;W 6.9 7.2 9.9 9.1 11.6 12.1;J 7.3 11.6 10.3 8.7 14 11.7", "Applique à bougie", "Candle Sconce", "stone", True, lum=12)
def lanterne(x, y, z): return f"I {x-2.5} {y} {z-2.5} {x+2.5} {y+1} {z+2.5};J {x-2} {y+1} {z-2} {x+2} {y+6} {z+2};I {x-2.5} {y+6} {z-2.5} {x+2.5} {y+7} {z+2.5};I {x-.4} {y+7} {z-.4} {x+.4} {y+9} {z+.4}"
meuble("grand_lustre", "I 7.4 6 7.4 8.6 16 8.6;f -8 6 6.5 24 9 9.5;f 6.5 6.1 -8 9.5 8.9 24;f -8 5.6 -8 -5 8.6 24;f 21 5.6 -8 24 8.6 24;f -5 5.5 -8 21 8.5 -5;f -5 5.5 21 21 8.5 24;"+";".join(lanterne(*q) for q in ((-6.5, -3.4, -6.5), (22.5, -3.4, -6.5), (-6.5, -3.4, 22.5), (22.5, -3.4, 22.5), (8, -3, 8))), "Grand lustre", "Grand Chandelier", "stone", True, lum=15)
def anneau(a, b, c=(8, 22, 8), e=.8):
    out = []
    for i in range(16):
        t = 2*np.pi*i/16; q, h = list(c), [e]*3; q[a] += 8.6*np.cos(t); q[b] += 8.6*np.sin(t); h[a] = .8+1.1*abs(np.sin(t)); h[b] = .8+1.1*abs(np.cos(t)); out.append("o "+" ".join(f"{q[j]-h[j]:.1f}" for j in range(3))+" "+" ".join(f"{q[j]+h[j]:.1f}" for j in range(3)))
    return ";".join(out)
meuble("sphere_armillaire", "f 2 0 2 14 2 14;f 4 2 4 6 8 6;f 10 2 4 12 8 6;f 4 2 10 6 8 12;f 10 2 10 12 8 12;f 3 8 3 13 10.5 13;o 7 10.5 7 9 13 9;o 6 20 6 10 24 10;o 7.7 13 7.7 8.3 31 8.3;"+";".join(anneau(*q) for q in ((0, 1), (2, 1), (0, 2))), "Sphère armillaire", "Armillary Sphere", "stone", bx=[[2, 0, 2, 14, 16, 14]])
meuble("coiffeuse", "f 0 11 3 16 13 16;Q 0 13 2.6 16 14 16;f 0 0 4 2 11 15;f 14 0 4 16 11 15;s 2 8 3.6 14 11 4.2;o 7.4 9 3.2 8.6 10 3.6;f 2 14 13.6 14 32 15.6;R 3.4 15.4 13 12.6 30.6 13.7;W 2 14 5 3.6 18 6.6;J 2.4 18 5.4 3.2 20 6.2;W 12.4 14 5 14 17 6.6;J 12.8 17 5.4 13.6 19 6.2;K 9 14 7 11 16 9", "Coiffeuse", "Dressing Table", bx=[[0, 0, 3, 16, 14, 16]], lum=9)
meuble("penderie", "f 0 0 4 1 32 16;f 15 0 4 16 32 16;f 0 0 4 16 2 16;f 0 30 4 16 32 16;s 1 2 15 15 30 16;o 1 26 9.5 15 27 10.5;F 2 9 6.5 4.4 26 13.5;W 5 11 6.5 7 26 13.5;E 7.6 8 6.5 10 26 13.5;u 10.6 12 6.5 12.2 26 13.5;F 12.6 10 6.5 14.4 26 13.5;b 2 2 7 6 4 13;r 9 2 7 13 4 13", "Penderie", "Clothes Rack", bx=[[0, 0, 4, 16, 16, 16]])
def tuiles_image(nom, f, l, c, fr, en, res=32):
    """Une grande image murale, coupee en blocs accroches au mur ; lue de gauche a droite et de haut en bas."""
    for i in range(l):
        for j in range(c): add(f"{nom}_{i}{j}", "panneau", (lambda i, j: lambda r: f(rng(nom))[i*res:i*res+res, j*res:j*res+res])(i, j), f"{fr} ({i*c+j+1}/{l*c})", f"{en} ({i*c+j+1}/{l*c})", "wool", .3, tool="axe")
def bruit(r, h, w, pas):
    g = r.random((h//pas+2, w//pas+2)); y, x = np.mgrid[0:h, 0:w]/pas; a, b = y.astype(int), x.astype(int); u, v = y-a, x-b; u, v = u*u*(3-2*u), v*v*(3-2*v); return (g[a, b]*(1-v)+g[a, b+1]*v)*(1-u)+(g[a+1, b]*(1-v)+g[a+1, b+1]*v)*u
def encadre(o, c=(84, 54, 30), n=4):
    h, w = o.shape[:2]; y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w-1-x), np.minimum(y, h-1-y)); m = e < n; o[m, :3] = np.array(c)*(.8+.25*((x+y) % 7 > 1))[m][:, None]; o[e == n-1, :3] = (206, 164, 84); o[..., 3] = 255; return o
def carte_monde(r):
    """Une carte inventee : des continents tires au hasard."""
    h, w = 96, 160; y, x = np.mgrid[0:h, 0:w]; e = .55*bruit(r, h, w, 24)+.3*bruit(r, h, w, 11)+.15*bruit(r, h, w, 5); e -= .22*np.maximum(np.abs(x-80)/80, np.abs(y-48)/48)**3; o = np.zeros((h, w, 4)); o[..., :3] = np.array((40, 78, 140))*(.92+.1*bruit(r, h, w, 6))[..., None]; o[e > .47, :3] = (66, 116, 168); t = e > .5; o[t, :3] = (np.array((112, 146, 74))*(.86+.3*bruit(r, h, w, 4))[..., None])[t]; o[e > .62, :3] = (150, 148, 96); o[e > .69, :3] = (206, 204, 198)
    b = t & ~(np.roll(t, 1, 0) & np.roll(t, -1, 0) & np.roll(t, 1, 1) & np.roll(t, -1, 1)); o[b, :3] = (222, 200, 140); m = np.minimum(np.minimum(x, w-1-x), np.minimum(y, h-1-y)); o[(m >= 4) & (m < 8+2*(((x//5+y//5) % 3) == 0)), :3] = (222, 194, 140)
    for i in range(-7, 8): o[78+i, 24, :3] = o[78, 24+i, :3] = (236, 214, 150)
    return encadre(o)
def tableau_manoir(r):
    h, w = 32, 96; y, x = np.mgrid[0:h, 0:w]; o = np.zeros((h, w, 4)); o[..., :3] = np.array((226, 176, 200))*(1-y/h*.1)[..., None]; o[bruit(r, h, w, 8)*(1-y/22) > .42, :3] = (246, 222, 226); l = 17+3*np.sin(x/9.)+2*np.sin(x/4.); o[y > l, :3] = (122, 112, 168); o[y > 22+np.sin(x/7.), :3] = (92, 138, 82)
    for a, b, c in ((36, 59, 15), (30, 37, 13), (58, 65, 13)): o[(x >= a) & (x <= b) & (y >= c) & (y < 24), :3] = (238, 230, 214); o[(y < c) & (y >= c-5) & (np.abs(x-(a+b)/2) <= (b-a)/2+1-(c-y)*.8), :3] = (98, 58, 164)
    for a in (33, 40, 44, 51, 55, 61): o[17:19, a:a+2, :3] = (92, 66, 50)
    o[20:24, 47:49, :3] = (84, 52, 30); o[(y > 23) & (r.random((h, w)) < .14), :3] = (188, 146, 224); return encadre(o, n=3)
def grande_rosace(r):
    h = w = 64; y, x = np.mgrid[0:h, 0:w]-31.5; o = np.zeros((h, w, 4)); o[..., :3] = np.array((96, 60, 142))*(.92+.12*r.random((h, w)))[..., None]; d = np.hypot(x, y); k = np.abs(np.cos(3*np.arctan2(y, x))); m = (d < 9+9*k) & (d > 4) & (k > .55) | (d < 2.6) | (np.abs(d-22) < .8); o[m, :3] = (228, 216, 240)
    e = np.maximum(np.abs(x), np.abs(y)); o[(e > 25) & (e < 27), :3] = (228, 216, 240); return encadre(o)
tuiles_image("carte_monde", carte_monde, 3, 5, "Carte du monde", "World Map"); tuiles_image("tableau_manoir", tableau_manoir, 1, 3, "Tableau du manoir", "Manor Painting"); tuiles_image("grande_rosace", grande_rosace, 2, 2, "Grande tapisserie", "Great Tapestry")
meuble("colonne_lit", "Q 5.4 0 5.4 10.6 16 10.6", "Colonne de lit", "Bed Post", "stone", bx=[[5, 0, 5, 11, 16, 11]]); meuble("colonne_lit_pied", "Q 5.4 0 5.4 10.6 16 10.6;Q 4 0 4 12 4 12", "Pied de colonne de lit", "Bed Post Base", "stone", bx=[[4, 0, 4, 12, 16, 12]])
meuble("voilage", ";".join(f"E {i*2} {13-(i%2)*1.5} 6.6 {i*2+2} 16 7.4" for i in range(8)), "Voilage de baldaquin", "Canopy Valance", "wool", True, tool="hoe", hard=.3)
