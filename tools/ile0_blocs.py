"""Les blocs des quatre villes de l'ile 0 : textures, modeles, etats, butin, etiquettes, noms, et la liste que lit world/TownBlocks (onepiece_ville.json).

Usage : python3 tools/ile0_blocs.py        (rien n'est tire au sort d'une fois a l'autre)
"""
import json, os
import numpy as np
from PIL import Image
RES = "src/main/resources/"; A = RES+"assets/onepiecemod/"; ID = "onepiecemod:"
def rng(name): return np.random.default_rng(sum(ord(c)*(i+7) for i, c in enumerate(name)))
def soft(r, cell):
    n = 16//cell; g = r.random((n, n)); g = np.pad(g, (0, 1), mode="wrap"); y, x = np.mgrid[0:16, 0:16]/cell; i, j = y.astype(int), x.astype(int); a, b = y-i, x-j
    return (g[i, j]*(1-b)+g[i, j+1]*b)*(1-a)+(g[i+1, j]*(1-b)+g[i+1, j+1]*b)*a
def img(base, k):
    out = np.zeros((16, 16, 4)); out[..., :3] = np.clip(np.array(base, float)*np.asarray(k)[..., None], 0, 255); out[..., 3] = 255; return out
Y, X = np.mgrid[0:16, 0:16]
def tuiles(c):
    def f(r):
        k = np.ones((16, 16))
        for row in range(4):
            for col in range(-1, 5):
                x0 = col*4+(row % 2)*2; t = .86+.26*r.random()
                for dx in range(4):
                    x = (x0+dx) % 16; k[row*4:row*4+4, x] = t*(1.08, 1.0, .94, .72)[dx]
        k[3::4] *= .66; k[0::4] *= 1.1; return img(c, k*(1+.08*(r.random((16, 16))-.5)))
    return f
def chaume(r):
    k = .84+.3*r.random((16, 16)); k = (k+np.roll(k, 1, 0)+np.roll(k, 2, 0))/3; k[7] *= .72; k[15] *= .68; k[8] *= 1.1; k[0] *= 1.1; k *= .88+.24*r.random((1, 16)); return img((222, 178, 72), k)
def crepi(c): return lambda r: img(c, .95+.07*soft(r, 4)+.05*(soft(r, 2)-.5)+.03*(r.random((16, 16))-.5))
def briques(c, rows=2, joint=.8, vary=.1):
    def f(r):
        h = 16//(rows*2); k = np.ones((16, 16))
        for row in range(rows*2):
            off = 4*(row % 2)
            for col in range(2): t = 1+vary*(r.random()-.5)*2; k[row*h:(row+1)*h, [(off+col*8+i) % 16 for i in range(8)]] = t
            k[(row+1)*h-1] *= joint; k[row*h] *= 1.05; k[row*h:(row+1)*h, [(off+7) % 16, (off+15) % 16]] *= joint
        return img(c, k*(1+.06*(soft(r, 2)-.5)+.04*(r.random((16, 16))-.5)))
    return f
def pave(cs):
    def f(r):
        out = np.zeros((16, 16, 4)); out[..., 3] = 255; lab = np.zeros((16, 16), int); n = 0
        for y0, h in ((0, 5), (5, 6), (11, 5)):
            x = int(r.integers(0, 4)); left = 16
            while left > 0: w = min(left, int(r.integers(4, 8))); w = left if left-w < 3 else w; lab[np.ix_(range(y0, y0+h), [(x+i) % 16 for i in range(w)])] = n; x += w; left -= w; n += 1
        for i in range(n):
            m = lab == i; c = np.array(cs[int(r.integers(len(cs)))], float)*(.93+.14*r.random()); out[m, :3] = c
        e = (lab != np.roll(lab, -1, 0)) | (lab != np.roll(lab, -1, 1)); out[..., :3] *= np.where(e, .76, 1.)[..., None]*(1+.07*(r.random((16, 16))-.5))[..., None]; return out
    return f
def roche(c): return lambda r: img(c, (.84+.2*soft(r, 4)+.12*soft(r, 2))*np.where((X+(Y//5)*7) % 11 == 0, .88, 1)*np.where(Y % 5 == 4, .92, 1))
def toile(c): return lambda r: img(c, (.95+.08*((X+Y) % 2)*.5+.05*soft(r, 4))*np.where(Y == 15, .84, 1))
def bois(c, planks=4, frame=False):
    def f(r):
        k = np.ones((16, 16)); h = 16//planks
        for i in range(planks): k[i*h:(i+1)*h] = .9+.2*r.random(); k[(i+1)*h-1] *= .7
        k *= .92+.16*np.repeat(r.random((16, 4)), 4, 1)
        if frame: k[:, :2] = .74; k[:, -2:] = .74; k[:2] = .8; k[-2:] = .66; k[:, 2] *= .7; k[:, 13] *= .8
        return img(c, k)
    return f
def dessus(kind):
    def f(r):
        o = bois((134, 92, 50), 4, True)(r)
        def dots(cs, n, s):
            for _ in range(n): y, x = r.integers(2, 14-s, 2); c = np.array(cs[int(r.integers(len(cs)))]); o[y:y+s, x:x+s, :3] = c*(.85+.25*r.random()); o[y, x, :3] = np.minimum(255, c*1.3); o[y+s-1, x:x+s, :3] *= .72
        o[2:14, 2:14, :3] = (74, 48, 28)
        if kind == "poisson":
            for i in range(4): y = 2+i*3; o[y:y+2, 3:12, :3] = np.array((168, 186, 200))*(.85+.25*r.random((2, 9, 1))); o[y, 4:11, :3] = (206, 220, 230); o[y:y+2, 12, :3] = (120, 138, 154); o[y, 3, :3] = (30, 30, 34)
        else: dots({"pomme": [(200, 38, 34), (222, 66, 44), (176, 28, 30)], "legume": [(104, 160, 58), (84, 138, 48), (236, 128, 40)], "pain": [(206, 146, 70), (188, 124, 54)], "fromage": [(244, 200, 78), (232, 180, 60)]}[kind], 34, 3)
        return o
    return f
def volet(r):
    o = bois((112, 72, 38), 8)(r); o[:, :2, :3] *= .75; o[:, 14:, :3] *= .75; o[:, 7:9, :3] *= .62; o[:2, :, :3] *= .8; o[14:, :, :3] *= .7; return o
def fenetre(r):
    o = np.zeros((16, 16, 4)); o[..., :3] = (180, 214, 232); o[..., 3] = 0; o[((X+Y) % 13 < 2) & (X < 8)] = (226, 240, 248, 255); w = bois((104, 68, 36), 4)(r); m = (X < 2) | (X > 13) | (Y < 2) | (Y > 13) | (X == 7) | (X == 8) | (Y == 7); o[m] = w[m]; return o
def lierre(fleur=None):
    def f(r):
        o = np.zeros((16, 16, 4)); g = soft(r, 2)+.4*r.random((16, 16)); m = g > .5; o[m, :3] = np.array((70, 128, 44))*(.7+.6*r.random((16, 16, 1)))[m]; o[m, 3] = 255
        if fleur:
            for _ in range(9): y, x = r.integers(1, 14, 2); o[y:y+2, x:x+2] = (*fleur, 255); o[y, x] = (*[min(255, v+36) for v in fleur], 255)
        return o
    return f
def etendard(a, b, bas=False):
    def f(r):
        o = toile(a)(r); o[:, 8:, :3] = toile(b)(r)[:, 8:, :3]; o[:, [0, 15], 3] = 0
        if bas: o[(Y > 8+np.abs(X-7.5)*-1+7)] = 0
        return o
    return f
def filet(r):
    o = np.zeros((16, 16, 4)); m = ((X+Y) % 5 == 0) | ((X-Y) % 5 == 0); o[m] = (206, 180, 128, 255); o[0, :] = (150, 112, 66, 255); return o
def fleurs(c, c2):
    def f(r):
        o = np.zeros((16, 16, 4))
        for _ in range(46): y, x = r.integers(4, 16), r.integers(0, 16); o[y, x] = (*[int(v*(.7+.5*r.random())) for v in (78, 142, 50)], 255)
        o[10:, :, 3] = 255; m = o[..., :3].sum(-1) == 0; o[m, :3] = (70, 126, 44)
        for _ in range(12): y, x = r.integers(1, 10), r.integers(0, 14); o[y:y+3, x:x+3] = (*c, 255); o[y+1, x+1] = (*c2, 255)
        return o
    return f
def feuilles(c, dots=None, holes=.12):
    def f(r):
        o = img(c, .66+.6*r.random((16, 16))*.8+.2*soft(r, 4)); o[r.random((16, 16)) < holes] = 0
        if dots:
            for _ in range(5): y, x = r.integers(1, 13, 2); o[y:y+3, x:x+3] = (*dots, 255); o[y, x] = (*[min(255, v+60) for v in dots], 255); o[y+2, x+2, :3] *= .7
        return o
    return f
def ecorce(r): k = np.where(Y % 4 == 3, .66, 1.)*np.where((X+Y//4*3) % 5 == 0, .84, 1.); return img((150, 112, 66), k*(.9+.2*r.random((16, 16))))
def cerne(r): d = np.hypot(X-7.5, Y-7.5); return img((186, 146, 90), .86+.14*np.sin(d*2.2))
def bouteilles(r):
    o = bois((92, 58, 32), 4)(r); o[:, :, :3] *= .8
    for y0 in (1, 9):
        o[y0:y0+6, 1:15, :3] = (46, 28, 18); o[y0+6, :, :3] = (150, 102, 56)
        for x in range(2, 14, 3): c = [(60, 120, 66), (168, 62, 44), (70, 104, 150), (196, 150, 60)][int(r.integers(4))]; o[y0+2:y0+6, x:x+2, :3] = c; o[y0:y0+2, x, :3] = np.array(c)*1.2
    return o
def tapis(c, c2): 
    def f(r): o = toile(c)(r); m = (X < 2) | (X > 13) | (Y < 2) | (Y > 13); o[m, :3] = np.array(c2)*.95; return o
    return f
ROUGE, VIOLET, VERT = (164, 62, 46), (74, 58, 122), (52, 104, 66); C = {}
def add(name, kind, tex, fr, en, sound="stone", hard=1.5, light=0, tool="pickaxe", **more): C[name] = dict(name=name, kind=kind, tex=tex, fr=fr, en=en, sound=sound, hard=hard, light=light, tool=tool, **more)
for n, c, fr, en in (("tuile_rouge", ROUGE, "Tuiles rouges", "Red Roof Tiles"), ("tuile_violette", VIOLET, "Tuiles violettes", "Purple Roof Tiles"), ("tuile_verte", VERT, "Tuiles vertes", "Green Roof Tiles")): add(n, "plein", tuiles(c), fr, en)
add("chaume", "plein", chaume, "Chaume", "Thatch", "grass", .6, tool="hoe")
for n, c, fr, en in (("blanc", (240, 234, 222), "blanc", "White"), ("creme", (238, 220, 184), "crème", "Cream"), ("jaune", (240, 198, 94), "jaune", "Yellow"), ("rose", (222, 142, 130), "rose", "Pink"), ("bleu", (122, 172, 214), "bleu", "Blue"), ("turquoise", (72, 164, 164), "turquoise", "Turquoise")): add("crepi_"+n, "plein", crepi(c), f"Crépi {fr}", f"{en} Plaster")
add("calcaire", "plein", briques((232, 220, 194), 2, .87, .05), "Calcaire taillé", "Cut Limestone"); add("calcaire_lisse", "plein", crepi((240, 230, 208)), "Calcaire lisse", "Smooth Limestone"); add("roche_blanche", "plein", roche((232, 230, 226)), "Roche blanche", "White Rock")
add("pave_gris", "plein", pave([(146, 148, 154), (158, 158, 162), (134, 136, 144)]), "Pavés gris", "Grey Cobbles"); add("pave_clair", "plein", pave([(206, 190, 160), (194, 178, 150), (170, 164, 156)]), "Pavés clairs", "Pale Cobbles")
for n, c, fr, en in (("rouge", (196, 44, 42), "rouge", "Red"), ("blanche", (240, 236, 228), "blanche", "White"), ("bleue", (52, 82, 176), "bleue", "Blue"), ("jaune", (244, 194, 60), "jaune", "Yellow")): add("toile_"+n, "plein", toile(c), f"Toile {fr}", f"{en} Canvas", "wool", .6, tool="hoe")
CAISSE = bois((150, 104, 58), 4, True)
add("caisse", "cube", CAISSE, "Caisse", "Crate", "wood", 1.5, tool="axe")
for n, fr, en in (("poisson", "de poissons", "Fish"), ("pomme", "de pommes", "Apple"), ("legume", "de légumes", "Vegetable"), ("pain", "de pain", "Bread"), ("fromage", "de fromages", "Cheese")): add("caisse_"+n, "caisse", dessus(n), f"Caisse {fr}", f"{en} Crate", "wood", 1.5, tool="axe")
add("volet", "panneau", volet, "Volet", "Shutter", "wood", 1, tool="axe", solid=True); add("fenetre", "vitre", fenetre, "Fenêtre à croisillons", "Lattice Window", "glass", .4, tool="axe")
add("lierre", "panneau", lierre(), "Lierre", "Ivy", "vine", .2, tool="hoe"); add("lierre_fleuri", "panneau", lierre((206, 104, 184)), "Lierre fleuri", "Flowering Ivy", "vine", .2, tool="hoe"); add("filet", "panneau", filet, "Filet de pêche", "Fishing Net", "wool", .3, tool="hoe")
R, J, V, O = (178, 36, 40), (236, 188, 72), (70, 46, 126), (226, 182, 84)
add("etendard_rouge", "panneau", etendard(R, J), "Étendard rouge et jaune", "Red and Yellow Standard", "wool", .3, tool="hoe"); add("etendard_rouge_bas", "panneau", etendard(R, J, True), "Bas d'étendard rouge", "Red Standard Tail", "wool", .3, tool="hoe")
add("etendard_violet", "panneau", etendard(V, V), "Étendard violet", "Purple Standard", "wool", .3, tool="hoe"); add("etendard_violet_bas", "panneau", etendard(V, O, True), "Bas d'étendard violet", "Purple Standard Tail", "wool", .3, tool="hoe")
add("jardiniere_rouge", "jardiniere", fleurs((206, 44, 40), (244, 190, 70)), "Jardinière rouge", "Red Flower Box", "wood", .6, tool="axe"); add("jardiniere_violette", "jardiniere", fleurs((190, 110, 206), (250, 226, 120)), "Jardinière violette", "Purple Flower Box", "wood", .6, tool="axe")
add("table_bois", "table", bois((140, 94, 50), 4), "Table en bois", "Wooden Table", "wood", 1, tool="axe"); add("tabouret", "tabouret", bois((128, 84, 44), 4), "Tabouret", "Stool", "wood", 1, tool="axe")
add("etagere_bouteilles", "face", bouteilles, "Étagère à bouteilles", "Bottle Shelf", "wood", 1.5, tool="axe")
add("tronc_palmier", "tronc", ecorce, "Tronc de palmier", "Palm Trunk", "wood", 2, tool="axe"); add("feuilles_palmier", "feuilles", feuilles((78, 146, 46)), "Feuilles de palmier", "Palm Leaves", "grass", .2, tool="hoe"); add("feuilles_pommier", "feuilles", feuilles((66, 120, 42), (206, 44, 36)), "Feuilles de pommier", "Apple Leaves", "grass", .2, tool="hoe")
add("moyeu_moulin", "moulin", bois((112, 74, 40), 4, True), "Ailes de moulin", "Windmill Sails", "wood", 2, tool="axe")

# --- la vie des villages : linge, guirlandes, tonneaux fleuris, cultures, sacs
def linge(r):
    o = np.zeros((16, 16, 4)); o[0, :] = (120, 92, 60, 255)
    for x, w, h, c in ((1, 5, 10, (236, 232, 222)), (7, 3, 7, (110, 150, 196)), (11, 4, 12, (204, 92, 80))): o[1:1+h, x:x+w, :3] = np.array(c)*(.9+.14*r.random((h, w, 1))); o[1:1+h, x:x+w, 3] = 255; o[1:1+h, x+w-1, :3] *= .86; o[h-1, x:x+w, :3] *= .9
    return o
def fanions(r):
    o = np.zeros((16, 16, 4)); o[0, :] = (110, 82, 52, 255)
    for i, c in enumerate(((196, 44, 42), (244, 194, 60), (240, 236, 228))):
        for y in range(6): x0, x1 = i*5+y//2, i*5+5-y//2; o[1+y, x0:x1] = (*[v*(1-.03*y) for v in c], 255)
    return o
def pousse(tige, tetes, haut, n=6):
    def f(r):
        o = np.zeros((16, 16, 4))
        for i in range(n):
            x = int((i+.5)*16/n+r.integers(-1, 2)) % 16; top = 16-haut+int(r.integers(0, 4)); o[top:, x] = (*[v*(.8+.35*r.random()) for v in tige], 255)
            for _ in range(5): y, d = int(r.integers(top+2, 16)), int(r.choice([-1, 1])); 0 <= x+d < 16 and o.__setitem__((y, x+d), (*[v*(.75+.35*r.random()) for v in tige], 255))
            for y in range(top, min(16, top+5)):
                for d in (-1, 0, 1): 0 <= x+d < 16 and r.random() < .72 and o.__setitem__((y, x+d), (*[min(255, v*(.8+.4*r.random())) for v in tetes], 255))
        return o
    return f
def grappes(c):
    def f(r):
        o = lierre()(r); o[14:, :, 3] = 0; o[:, 7:9] = (112, 80, 50, 255)
        for _ in range(6): y, x = r.integers(3, 12), r.integers(0, 14); o[y:y+3, x:x+2] = (*c, 255); o[y, x] = (*[min(255, v+50) for v in c], 255)
        return o
    return f
def jute(r): o = img((196, 164, 112), .88+.1*((X//2+Y//2) % 2)+.12*r.random((16, 16))); o[2:4, :, :3] = (130, 98, 60); return o
add("linge", "panneau", linge, "Linge qui sèche", "Drying Laundry", "wool", .3, tool="hoe"); add("fanions", "panneau", fanions, "Guirlande de fanions", "Pennant Garland", "wool", .3, tool="hoe")
add("tonneau_rouge", "tonneau", fleurs((206, 44, 40), (244, 190, 70)), "Tonneau fleuri rouge", "Red Flower Barrel", "wood", .8, tool="axe"); add("tonneau_violet", "tonneau", fleurs((190, 110, 206), (250, 226, 120)), "Tonneau fleuri violet", "Purple Flower Barrel", "wood", .8, tool="axe")
add("lavande", "plante", pousse((96, 138, 78), (152, 106, 208), 13), "Lavande", "Lavender", "grass", 0, tool="hoe"); add("tomates", "plante", grappes((214, 52, 40)), "Pied de tomates", "Tomato Plant", "grass", 0, tool="hoe"); add("vigne", "plante", grappes((104, 52, 140)), "Pied de vigne", "Grape Vine", "grass", 0, tool="hoe"); add("ble_murs", "plante", pousse((206, 170, 74), (236, 200, 92), 16, 8), "Blés mûrs", "Ripe Wheat", "grass", 0, tool="hoe")
add("sac", "sac", jute, "Sac de farine", "Flour Sack", "wool", .5, tool="hoe")

# --- la rue : enseignes, affiches, ampoules, poteries, ardoises, seaux
ICONES = {
 "pain": ("Enseigne de boulanger", "Baker Sign", (206, 146, 70), "..........|..######..|.########.|##.##.##.#|##########|.########.|.........."),
 "poisson": ("Enseigne de poissonnier", "Fishmonger Sign", (120, 170, 206), "..........|..#####..#|.######.##|#.########|.######.##|..#####..#|.........."),
 "epee": ("Enseigne de forgeron", "Blacksmith Sign", (206, 210, 218), "........##|.......##.|......##..|.#...##...|..#.##....|...##.....|..#..#....|.#........"),
 "potion": ("Enseigne d'apothicaire", "Apothecary Sign", (196, 70, 120), "...####...|....##....|....##....|...####...|..######..|..######..|...####..."),
 "chope": ("Enseigne d'auberge", "Inn Sign", (236, 184, 70), ".######...|.########.|.######.#.|.######.#.|.########.|.######...|.######..."),
 "livre": ("Enseigne de libraire", "Bookshop Sign", (92, 130, 200), "..........|####..####|#####.####|#####.####|#####.####|.########.|....##...."),
 "ancre": ("Enseigne de marin", "Sailor Sign", (210, 214, 222), "....##....|...#..#...|....##....|..######..|....##....|#...##...#|##..##..##|.########."),
 "fleur": ("Enseigne de fleuriste", "Florist Sign", (232, 120, 170), "...####...|..##..##..|..#.##.#..|..##..##..|...####...|....##....|..####....|....##....")}
def enseigne(c, plan):
    def f(r):
        o = bois((120, 80, 44), 4, True)(r); o[2:14, 2:14, :3] = np.array((74, 48, 30))*(.92+.12*r.random((12, 12, 1)))
        for y, l in enumerate(plan.split("|")):
            for x, q in enumerate(l):
                if q == "#": o[4+y, 3+x, :3] = np.clip(np.array(c)*(1.12-.05*y), 0, 255)
        return o
    return f
for n, (fr_, en_, c, plan) in ICONES.items(): add("enseigne_"+n, "enseigne", enseigne(c, plan), fr_, en_, "wood", .6, tool="axe")
def affiche(r):
    o = np.zeros((16, 16, 4))
    for x, y, w, h, c in ((1, 2, 7, 9, (232, 216, 176)), (9, 1, 6, 7, (222, 200, 156)), (9, 9, 5, 6, (240, 230, 202))):
        o[y:y+h, x:x+w, :3] = np.array(c)*(.94+.1*r.random((h, w, 1))); o[y:y+h, x:x+w, 3] = 255; o[y, x+w//2, :3] = (150, 40, 36)
        for q in range(y+2, y+h-1, 2): o[q, x+1:x+w-1-int(r.integers(0, 2)), :3] = (112, 90, 66)
    o[4:8, 2:7, :3] = (150, 116, 80); return o
def ampoules(r):
    o = np.zeros((16, 16, 4))
    for x in range(16): o[int(round(1.6*np.sin(np.pi*x/15))), x] = (70, 54, 40, 255)
    for x, c in ((2, (255, 226, 130)), (7, (255, 198, 96)), (12, (255, 236, 170))): y = int(round(1.6*np.sin(np.pi*x/15)))+1; o[y:y+4, x:x+3] = (*c, 255); o[y, x:x+3] = (96, 72, 48, 255); o[y+2, x+1] = (255, 252, 226, 255)
    return o
def terre(r): k = .9+.14*soft(r, 4)+.05*r.random((16, 16)); o = img((190, 104, 66), k); o[4:6, :, :3] = (228, 196, 146); o[9, :, :3] = (120, 62, 42); return o
def ardoise(r):
    o = bois((132, 90, 50), 4, True)(r); o[2:14, 2:14, :3] = (44, 52, 50)
    for y, a, b, c in ((4, 4, 11, (240, 236, 220)), (7, 3, 9, (236, 196, 96)), (9, 3, 12, (224, 224, 216)), (11, 3, 8, (236, 140, 130))): o[y, a:b, :3] = c
    return o
add("affiche", "panneau", affiche, "Affiches", "Notices", "wool", .2, tool="hoe"); add("ampoules", "panneau", ampoules, "Guirlande de lanternes", "Lantern Garland", "wool", .2, light=12, tool="hoe")
add("poteries", "table", terre, "Poteries", "Pottery", "stone", .5, bx=[[1, 0, 2, 7, 9, 8], [2, 9, 3, 6, 11, 7], [8, 0, 7, 15, 6, 14], [9, 6, 8, 14, 8, 13], [3, 0, 10, 7, 5, 14]])
add("ardoise", "jardiniere", ardoise, "Ardoise de menu", "Menu Board", "wood", .6, tool="axe", bx=[[2, 0, 6, 14, 15, 8], [2, 0, 9, 4, 13, 11], [12, 0, 9, 14, 13, 11]])
add("seau", "table", bois((140, 104, 62), 4), "Seau", "Bucket", "wood", .5, tool="axe", bx=[[4, 0, 4, 12, 8, 12], [3, 8, 3, 13, 9, 13]])

YROT = {"north": 0, "east": 90, "south": 180, "west": 270}
def dump(path, o): os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(o, open(path, "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
def png(name, a): os.makedirs(A+"textures/block/ville", exist_ok=True); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(A+f"textures/block/ville/{name}.png")
def turned(model, **k): return {f"facing={f}": {"model": model, **({"y": y} if y else {})} for f, y in YROT.items()}
def stairs(name):
    v = {}
    for f, y0 in {"east": 0, "south": 90, "west": 180, "north": 270}.items():
        for half in ("bottom", "top"):
            for shape in ("straight", "outer_right", "outer_left", "inner_right", "inner_left"):
                y = y0+(0 if half == "bottom" else (90 if shape.endswith("right") else 0))-(90 if half == "bottom" and shape.endswith("left") else 0); m = name+("_inner" if shape[0] == "i" else "_outer" if shape[0] == "o" else ""); e = {"model": ID+"block/ville/"+m}
                if half == "top": e["x"] = 180
                if y % 360: e["y"] = y % 360
                if len(e) > 1: e["uvlock"] = True
                v[f"facing={f},half={half},shape={shape}"] = e
    return v
def el(a, b, faces, **k): return {"from": a, "to": b, "faces": {f: {"texture": t, **({"uv": u} if u else {})} for f, t, u in faces}, **k}
ALLF = ("north", "south", "east", "west", "up", "down")
def box(a, b, t="#t"): return el(a, b, [(f, t, None) for f in ALLF])
def boxes(name):
    if "bx" in C[name]: return C[name]["bx"]
    return formes(name)
def formes(name):  # la forme de chaque bloc, en seiziemes, tourne vers le nord
    return {"panneau": [[0, 0, 14.5, 16, 16, 15.5]], "vitre": [[0, 0, 7, 16, 16, 9]], "jardiniere": [[0, 0, 7, 16, 7, 16]], "table": [[0, 13, 0, 16, 16, 16], [6, 0, 6, 10, 13, 10]], "enseigne": [[7, 1, 2, 9, 13, 14]], "tonneau": [[1, 0, 1, 15, 10, 15]], "plante": [[2, 0, 2, 14, 14, 14]], "sac": [[2, 0, 3, 14, 11, 13], [5, 11, 6, 11, 14, 10]], "tabouret": [[2, 8, 2, 14, 10, 14], [3, 0, 3, 5, 8, 5], [11, 0, 3, 13, 8, 5], [3, 0, 11, 5, 8, 13], [11, 0, 11, 13, 8, 13]]}.get(C[name]["kind"], [[0, 0, 0, 16, 16, 16]])
def names(b): return [b["name"]]+([b["name"]+"_escalier", b["name"]+"_dalle"] if b["kind"] == "plein" else [])
def main():
    fr, en, out, tools = {}, {}, [], {}
    for b in C.values():
        n, k = b["name"], b["kind"]; t = ID+"block/ville/"+n; M = A+"models/block/ville/"; png(n, b["tex"](rng(n))); fr["block.onepiecemod."+n], en["block.onepiecemod."+n] = b["fr"], b["en"]; item = {"parent": t}; cut = {"render_type": "minecraft:cutout"}
        if k == "plein":
            dump(M+n+".json", {"parent": "minecraft:block/cube_all", "textures": {"all": t}}); s = {"textures": {"bottom": t, "top": t, "side": t}}
            for suf, p in (("_escalier", "stairs"), ("_escalier_inner", "inner_stairs"), ("_escalier_outer", "outer_stairs"), ("_dalle", "slab"), ("_dalle_top", "slab_top")): dump(M+n+suf+".json", {"parent": "minecraft:block/"+p, **s})
            dump(A+f"blockstates/{n}.json", {"variants": {"": {"model": t}}}); dump(A+f"blockstates/{n}_escalier.json", {"variants": stairs(n+"_escalier")}); dump(A+f"blockstates/{n}_dalle.json", {"variants": {"type=bottom": {"model": t+"_dalle"}, "type=top": {"model": t+"_dalle_top"}, "type=double": {"model": t}}})
            for suf, f, e in (("_escalier", "Escalier : ", " Stairs"), ("_dalle", "Dalle : ", " Slab")): dump(A+f"models/item/{n+suf}.json", {"parent": t+suf}); fr["block.onepiecemod."+n+suf], en["block.onepiecemod."+n+suf] = f+b["fr"].lower(), b["en"]+e
        elif k in ("cube", "feuilles"): dump(M+n+".json", {"parent": "minecraft:block/cube_all" if k == "cube" else "minecraft:block/leaves", "textures": {"all": t}, **({"render_type": "minecraft:cutout_mipped"} if k == "feuilles" else {})}); dump(A+f"blockstates/{n}.json", {"variants": {"": {"model": t}}})
        elif k == "caisse": c = ID+"block/ville/caisse"; dump(M+n+".json", {"parent": "minecraft:block/cube_bottom_top", "textures": {"top": t, "bottom": c, "side": c}}); dump(A+f"blockstates/{n}.json", {"variants": {"": {"model": t}}})
        elif k == "tronc": png(n+"_bout", cerne(rng(n))); s = {"textures": {"end": t+"_bout", "side": t}}; dump(M+n+".json", {"parent": "minecraft:block/cube_column", **s}); dump(A+f"blockstates/{n}.json", {"variants": {"axis=y": {"model": t}, "axis=x": {"model": t, "x": 90, "y": 90}, "axis=z": {"model": t, "x": 90}}})
        elif k == "face": c = "minecraft:block/spruce_planks"; dump(M+n+".json", {"parent": "minecraft:block/orientable", "textures": {"top": c, "front": t, "side": c}}); dump(A+f"blockstates/{n}.json", {"variants": turned(t)})
        elif k == "moulin": dump(M+n+".json", {"parent": "minecraft:block/cube_all", "textures": {"all": t}}); dump(A+f"blockstates/{n}.json", {"variants": turned(t)})
        elif k == "plante": dump(M+n+".json", {"parent": "minecraft:block/cross", "textures": {"cross": t}, **cut}); dump(A+f"blockstates/{n}.json", {"variants": {"": {"model": t}}}); item = {"parent": "minecraft:item/generated", "textures": {"layer0": t}}
        else:
            tx = {"t": t, "particle": t}; bs = boxes(n)
            if k == "panneau": E = [el([0, 0, 15], [16, 16, 15], [("north", "#t", [0, 0, 16, 16]), ("south", "#t", [16, 0, 0, 16])])] if not b.get("solid") else [box([0, 0, 14.5], [16, 16, 15.5])]
            elif k == "vitre": E = [el([0, 0, 7], [16, 16, 9], [("north", "#t", None), ("south", "#t", None), ("east", "#w", [0, 0, 2, 16]), ("west", "#w", [0, 0, 2, 16]), ("up", "#w", [0, 0, 16, 2]), ("down", "#w", [0, 0, 16, 2])])]; tx["w"] = "minecraft:block/spruce_planks"
            elif k == "enseigne": tx["w"] = "minecraft:block/dark_oak_planks"; E = [el([7, 1, 2], [9, 13, 14], [("east", "#t", None), ("west", "#t", None), ("north", "#w", None), ("south", "#w", None), ("up", "#w", None), ("down", "#w", None)]), box([7.25, 14, 0], [8.75, 15.5, 16], "#w"), box([7.6, 13, 4], [8.4, 14, 5], "#w"), box([7.6, 13, 11], [8.4, 14, 12], "#w")]
            elif k == "jardiniere" and "bx" not in b: tx["w"] = "minecraft:block/spruce_planks"; E = [box([0, 0, 8], [16, 6, 16], "#w"), el([0, 6, 8.5], [16, 15, 15.5], [("north", "#t", [0, 0, 16, 16]), ("south", "#t", [0, 0, 16, 16]), ("east", "#t", [0, 0, 8, 16]), ("west", "#t", [0, 0, 8, 16]), ("up", "#t", [0, 0, 16, 8])])]
            elif k == "tonneau": tx.update(w="minecraft:block/barrel_side", d="minecraft:block/dirt"); E = [box([1, 0, 1], [15, 10, 15], "#w"), el([2, 10, 2], [14, 10.1, 14], [("up", "#d", None)])]+[el([1, 10, 4], [15, 22, 4], [("north", "#t", [0, 0, 16, 16]), ("south", "#t", [0, 0, 16, 16])]), el([1, 10, 11], [15, 22, 11], [("north", "#t", [0, 0, 16, 16]), ("south", "#t", [0, 0, 16, 16])]), el([5, 10, 1], [5, 21, 15], [("east", "#t", [0, 0, 16, 16]), ("west", "#t", [0, 0, 16, 16])]), el([12, 10, 1], [12, 21, 15], [("east", "#t", [0, 0, 16, 16]), ("west", "#t", [0, 0, 16, 16])])]
            else: E = [box(q[:3], q[3:]) for q in bs]
            dump(M+n+".json", {"parent": "minecraft:block/block", "textures": tx, "elements": E, "ambientocclusion": False, **cut}); dump(A+f"blockstates/{n}.json", {"variants": turned(t) if k in ("panneau", "vitre", "jardiniere", "enseigne") else {"": {"model": t}}})
            if k == "panneau": item = {"parent": "minecraft:item/generated", "textures": {"layer0": t}}
        dump(A+f"models/item/{n}.json", item); out.append({q: b[q] for q in ("name", "kind", "sound", "hard", "light")} | {"solid": bool(b.get("solid")), "boxes": boxes(n)})
        for m in names(b): tools.setdefault(b["tool"], []).append(ID+m); dump(RES+f"data/onepiecemod/loot_table/blocks/{m}.json", {"type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": ID+m}], "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
    dump(RES+"onepiece_ville.json", out)
    for t, ns in tools.items():
        p = RES+f"data/minecraft/tags/block/mineable/{t}.json"; d = json.load(open(p)) if os.path.exists(p) else {"values": []}; d["values"] += [n for n in ns if n not in d["values"]]; json.dump(d, open(p, "w"), indent=2)
    for tag, ns in (("leaves", ["feuilles_palmier", "feuilles_pommier"]),): p = RES+f"data/minecraft/tags/block/{tag}.json"; d = json.load(open(p)); d["values"] += [ID+n for n in ns if ID+n not in d["values"]]; json.dump(d, open(p, "w"), indent=2)
    for l, d in (("fr_fr", fr), ("en_us", en)):
        p = A+f"lang/{l}.json"; s = open(p, encoding="utf-8").read().rstrip(); old = json.loads(s); new = {k: v for k, v in d.items() if k not in old}
        if new: s = s[:-1].rstrip()+",\n"+",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in new.items())+"\n}\n"; json.loads(s); open(p, "w", encoding="utf-8").write(s)
    print(len(out), "familles", sum(len(names(b)) for b in C.values()), "blocs")
if __name__ == "__main__": main()
