"""Les blocs des quatre villes de l'ile 0 : textures, modeles, etats, butin, etiquettes, noms, et la liste que lit world/TownBlocks (onepiece_ville.json).

Usage : python3 tools/ile0_blocs.py        (rien n'est tire au sort d'une fois a l'autre)
"""
import json, os
import numpy as np
from PIL import Image
RES = "src/main/resources/"; A = RES+"assets/onepiecemod/"; ID = "onepiecemod:"
SUITE = []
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
ROUGE, VIOLET, VERT = (164, 62, 46), (94, 50, 176), (52, 104, 66); C = {}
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

# ------------------------------------------------------------------ les meubles : des modeles en 3D, faits de petits paves
MAT = dict(b="spruce_planks", c="oak_planks", f="dark_oak_planks", s="stripped_spruce_log", w="white_wool", r="red_wool", u="blue_wool", g="green_wool", y="yellow_wool", P="purple_wool", K="pink_wool", L="light_blue_wool", O="orange_wool", m="iron_block", o="gold_block",
           t="terracotta", q="quartz_block_bottom", h="hay_block_side", d="dirt", n="@pain_mat", p="@papier", v="@feuilles_palmier", C="@carte_g", N="bricks", S="smooth_stone", l="brown_wool", k="spruce_log", X="stone_bricks", B="@bardeau", Q="@calcaire_lisse", F="@etoffe_violette", E="@etoffe_lilas", W="@etoffe_creme", A="@fleurs_lilas", Z="copper_block", I="polished_blackstone", J="@flamme", R="light_gray_stained_glass")
def mat(k): t = MAT[k]; return ID+"block/ville/"+t[1:] if t[0] == "@" else ID+"block/nature/"+t[1:] if t[0] == "&" else "minecraft:block/"+t
def pain_mat(r): return img((206, 142, 66), .86+.2*soft(r, 4)+.08*r.random((16, 16)))
def papier(r): o = img((238, 228, 200), .94+.08*r.random((16, 16))); o[2:15:3, 2:14, :3] *= .74; return o
def meuble(name, spec, fr, en, sound="wood", mur=False, bx=None, tool="axe", hard=.8, lum=0): add(name, "meuble_mur" if mur else "meuble", None, fr, en, sound, hard, light=lum, tool=tool, el=spec, **({"bx": bx} if bx else {}))
def paves(spec): return [] if not spec else [(q[0], [float(v) for v in q[1:7]], q[7:]) for q in (l.split() for l in spec.split(";")) if q]
PIED4 = "{m} 2 0 2 4 {h} 4;{m} 12 0 2 14 {h} 4;{m} 2 0 12 4 {h} 14;{m} 12 0 12 14 {h} 14"
for col, k, fr, en in (("blanc", "w", "blanc", "White"), ("rouge", "r", "rouge", "Red")):
    base = f"b 0 2 4 16 6 16;{k} 0 6 3 16 10 13;{k} 0 10 11 16 19 16;b 2 0 5 4 2 7;b 12 0 5 14 2 7"
    for suf, extra, f2 in (("a", f";{k} 0 10 3 3 13 11", " (bout)"), ("m", "", " (milieu)"), ("b", f";{k} 13 10 3 16 13 11", " (autre bout)")): meuble(f"canape_{col}_{suf}", base+extra, f"Canapé {fr}{f2}", f"{en} Sofa", "wool", bx=[[0, 0, 3, 16, 10, 16], [0, 10, 11, 16, 16, 16]])
meuble("fauteuil", "b 1 2 3 15 5 15;l 3 5 2 13 9 12;l 1 5 11 15 18 15;l 1 5 2 4 12 11;l 12 5 2 15 12 11;b 2 0 3 4 2 5;b 12 0 3 14 2 5", "Fauteuil", "Armchair", "wool", bx=[[1, 0, 2, 15, 9, 15], [1, 9, 11, 15, 16, 15]])
meuble("chaise", "b 3 7 3 13 9 13;b 3 0 3 5 7 5;b 11 0 3 13 7 5;b 3 0 11 5 19 13;b 11 0 11 13 19 13;b 5 15 11.5 11 18 12.5;b 5 11 11.5 11 13 12.5", "Chaise", "Chair", bx=[[3, 0, 3, 13, 9, 13], [3, 9, 11, 13, 16, 13]])
meuble("banc_bois", "s 0 6 3 16 8 13;b 2 0 4 4 6 12;b 12 0 4 14 6 12", "Banc de bois", "Wooden Bench", bx=[[0, 0, 3, 16, 8, 13]])
KN = "o 7 {y} {z} 9 {y1} {z1}"
meuble("commode", "b 1 1 3 15 14 16;f 0 14 2 16 16 16;s 2 2 2 14 7 3;s 2 8 2 14 13 3;o 7 4 1 9 5 2;o 7 10 1 9 11 2;f 1 0 3 3 1 5;f 13 0 3 15 1 5", "Commode", "Dresser", bx=[[0, 0, 2, 16, 16, 16]])
meuble("chevet", "b 3 1 5 13 11 16;f 2 11 4 14 13 16;s 4 3 4 12 9 5;o 7 5.5 3 9 6.5 4;f 3 0 5 5 1 7;f 11 0 5 13 1 7", "Table de chevet", "Nightstand", bx=[[2, 0, 4, 14, 13, 16]])
meuble("armoire", "b 1 1 4 15 30 16;f 0 30 3 16 32 16;f 0 0 3 16 1 16;s 2 2 3 7.5 29 4;s 8.5 2 3 14 29 4;o 6 14 2 7 17 3;o 9 14 2 10 17 3", "Armoire", "Wardrobe", bx=[[0, 0, 3, 16, 16, 16]])
meuble("plan_travail", "b 0 0 4 16 13 16;q 0 13 3 16 16 16;s 1 2 3 15 11 4;o 7 9 2 9 10 3", "Plan de travail", "Countertop", bx=[[0, 0, 3, 16, 16, 16]])
meuble("evier", "b 0 0 4 16 11 16;q 0 13 3 16 16 5;q 0 13 13 16 16 16;q 0 13 5 3 16 13;q 13 13 5 16 16 13;m 3 11 5 13 13 13;s 1 2 3 7.5 10 4;s 8.5 2 3 15 10 4;m 7 16 13 9 21 15;m 7 20 9 9 21 13", "Évier", "Sink", bx=[[0, 0, 3, 16, 16, 16]])
meuble("placard_mural", "b 0 2 9 16 16 16;s 1 3 8 7.5 15 9;s 8.5 3 8 15 15 9;o 6 4 7 7 6 8;o 9 4 7 10 6 8", "Placard mural", "Wall Cabinet", bx=[[0, 2, 8, 16, 16, 16]])
meuble("comptoir", "b 0 0 2 16 14 14;f 0 14 1 16 16 15;s 1 2 1.4 7.5 12 2;s 8.5 2 1.4 15 12 2;f 0 0 1.4 16 1.5 2", "Comptoir", "Shop Counter", bx=[[0, 0, 1, 16, 16, 15]])
meuble("table_basse", "f 1 6 1 15 8 15;"+PIED4.format(m="b", h=6), "Table basse", "Coffee Table", bx=[[1, 0, 1, 15, 8, 15]])
meuble("table_nappe", "f 0 13 0 16 15.6 16;w 4 15.6 0 12 16 16;b 6 0 6 10 13 10;b 3 0 3 13 1.5 13", "Table avec nappe", "Table with Runner", bx=[[0, 13, 0, 16, 16, 16], [6, 0, 6, 10, 13, 10]])
meuble("bureau", "f 0 14 2 16 16 16;b 10 0 4 16 14 15;b 0 0 4 2 14 15;s 11 2 3 15 7 4;s 11 8 3 15 13 4;o 12.5 4 2 13.5 5 3;o 12.5 10 2 13.5 11 3;b 2 9 14 10 14 15", "Bureau", "Desk", bx=[[0, 0, 2, 16, 16, 16]])
meuble("etabli", "c 0 12 0 16 15 16;"+PIED4.format(m="b", h=12)+";b 2 3 3 14 4 13;m 1 15 3 9 15.5 5;b 9 15 2 13 16 6;c 3 15 9 15 16.5 11;c 2 15 12 11 16 14;m 12 15 12 15 18 15;s 3 4 4 12 7 12", "Établi de menuisier", "Carpenter Bench", bx=[[0, 0, 0, 16, 16, 16]])
# ce qu'on pose sur une table
def pose(n, spec, fr, en, s="wood", h=6): meuble(n, spec, fr, en, s, bx=[[2, 0, 2, 14, h, 14]], hard=.2)
pose("vase_fleurs", "t 6 0 6 10 5 10;v 5 5 5 11 8 11;K 4 7 5 7 10 8;K 9 7 8 12 10 11;w 8 8 4 10 11 7;K 6 9 8 9 12 11;w 5 7 9 7 9 11", "Vase de fleurs", "Flower Vase", "stone", 9)
pose("livre_ouvert", "f 2 0 4 14 .6 13;p 2.5 .6 4.5 7.8 1.8 12.5;p 8.2 .6 4.5 13.5 1.8 12.5;r 7.5 .6 4 8.5 1.4 13.4", "Livre ouvert", "Open Book", "wool", 2)
pose("pile_livres", "r 3 0 4 12 2 11;p 3.4 .3 3.8 12.2 1.7 10.6;u 4 2 5 13 4 12;g 3 4 4 11 6 11;y 5 6 5 12 7.5 11;r 13 0 9 15.5 5 14", "Pile de livres", "Book Stack", "wool", 8)
pose("plateau_pain", "b 1 0 2 15 1 14;n 2 1 3 6 4 13;n 7 1 3 10.5 4 13;n 11.5 1 3 14.5 4 13", "Plateau de pains", "Bread Tray", "wood", 4)
pose("assiettes", "q 1 0 2 7 .6 8;q 9 0 8 15 .6 14;n 2.5 .6 3.5 5.5 2 6.5;g 10.5 .6 9.5 12 1.6 12;O 12 .6 10 13.5 1.8 12.5;t 10 0 3 12.5 4 5.5;t 3 0 10 5.5 4 12.5", "Couverts", "Plates", "stone", 3)
pose("chopes", "b 3 0 4 7 6 8;w 3.4 6 4.4 6.6 7 7.6;b 7 1.5 5.4 8.4 5 6.6;b 10 0 9 14 6 13;w 10.4 6 9.4 13.6 7 12.6;b 8.6 1.5 10.4 10 5 11.6", "Chopes", "Mugs", "wood", 7)
pose("balance", "o 6 0 6 10 1.5 10;o 7.5 1.5 7.5 8.5 11 8.5;o 2 10 7.5 14 11 8.5;o 1 4 5.5 6 5 10.5;o 10 5 5.5 15 6 10.5;o 3.2 5 7.8 3.7 10 8.2;o 12.3 6 7.8 12.8 10 8.2;r 2.5 5 7 4.5 7 9", "Balance", "Scales", "stone", 11)
pose("globe", "f 4 0 4 12 1.5 12;f 7 1.5 7 9 4 9;L 4 4 4 12 12 12;L 5 3.2 5 11 12.8 11;L 3.2 5 5 12.8 11 11;L 5 5 3.2 11 11 12.8;g 5 7 2.9 9 10.5 13.1;g 2.9 6 6 13.1 9 9.5;o 7.6 2.5 2 8.4 13.5 2.6;o 7.6 13 2 8.4 14 14", "Globe", "Globe", "wood", 13)
pose("carte_posee", "C .5 0 .5 15.5 .4 15.5;f 0 0 0 1 1 1;o 11 .4 4 12.5 2.4 5.5;r 4 .4 10 5 2 11", "Carte étalée", "Spread Map", "wool", 1)
pose("pile_linge", "w 3 0 4 13 2.5 12;u 3 2.5 4 13 5 12;r 3.4 5 4.4 12.6 7 11.6;y 3 7 4 13 9 12", "Pile de linge", "Folded Cloth", "wool", 9)
meuble("telescope", "b 7 0 7 9 9 9;b 2 0 7 4 1.5 9;b 12 0 7 14 1.5 9;b 7 0 2 9 1.5 4;b 7 0 12 9 1.5 14;b 3 .5 7.5 13 1.5 8.5;b 7.5 .5 3 8.5 1.5 13;o 6 9 6 10 12 10 x 0;o 5.8 11 -1 10.2 15.4 11 x -22.5;f 5.4 10.6 -3 10.6 15.8 0 x -22.5;o 6.6 11.8 10 9.4 14.6 18 x -22.5", "Télescope", "Telescope", bx=[[4, 0, 4, 12, 16, 12]])
meuble("mannequin", "b 4 0 4 12 1 12;b 7 1 7 9 10 9;c 4 10 5 12 20 11;c 3 17 5.5 13 21 10.5;c 6.5 21 6.5 9.5 24.5 9.5;r 3.6 10 4.6 12.4 14 11.4;r 6 13 4.4 10 20 5", "Mannequin de couture", "Dress Form", bx=[[4, 0, 4, 12, 16, 12]])
meuble("armure", "f 3 0 3 13 1 13;m 4.5 1 6 7.5 11 10;m 8.5 1 6 11.5 11 10;m 4 11 5 12 22 11;m 1.5 13 6 4 22 10;m 12 13 6 14.5 22 10;m 5 23 5 11 30 11;f 5.6 25 4.8 10.4 26.5 5.2;r 7 30 6 9 32 12", "Armure sur pied", "Armour Display", "stone", bx=[[3, 0, 3, 13, 16, 13]])
meuble("metier", "f 1 0 3 3 26 5;f 13 0 3 15 26 5;f 1 0 12 3 14 14;f 13 0 12 15 14 14;f 1 24 2.5 15 26 5.5;f 1 9 2.5 15 11 5.5;f 1 12 11 15 14 14;r 3.4 11 3.4 12.6 16 4.4;"+";".join(f"w {3.4+i*1.4:.1f} 16 3.7 {3.9+i*1.4:.1f} 24 4.1" for i in range(7))+";w 3.4 11 5 12.6 11.6 12;b 3 4 5 13 5 12", "Métier à tisser", "Weaving Loom", bx=[[1, 0, 2, 15, 16, 14]])
# les etageres garnies, adossees au mur
CADRE = "f 0 0 7 1 16 16;f 15 0 7 16 16 16;b 1 0 7 15 1 15;b 1 8 7 15 9 15;b 0 0 15 16 16 16;"
def rang(items, z=(8.5, 14)):
    out = []
    for y0 in (1, 9):
        x = 1.4
        for k, w_, h_ in items[y0 == 9]: out.append(f"{k} {x:.1f} {y0} {z[0]} {x+w_:.1f} {y0+h_} {z[1]}"); x += w_+.35
    return ";".join(out)
def etagere(n, items, fr, en, z=(8.5, 14)): meuble("etagere_"+n, CADRE+rang(items, z), "Étagère : "+fr, en+" Shelf", bx=[[0, 0, 7, 16, 16, 16]])
etagere("livres", ([("r", 1.6, 5.6), ("u", 1.4, 6), ("g", 1.8, 5), ("y", 1.3, 5.6), ("r", 1.5, 6), ("P", 1.6, 5.2), ("u", 1.6, 5.8)], [("g", 1.5, 6), ("r", 1.8, 5.4), ("O", 1.3, 5.8), ("u", 1.6, 5), ("w", 1.4, 5.8), ("g", 1.6, 5.6), ("r", 1.4, 6)]), "livres", "Book")
etagere("pots", ([("t", 3.4, 5), ("q", 2.8, 4), ("t", 2.6, 6), ("q", 3, 4.6)], [("q", 2.8, 5), ("t", 3, 4), ("O", 2.8, 4.6), ("t", 3, 5.6)]), "pots", "Jar", (9, 13.5))
etagere("potions", ([("K", 2.4, 4), ("w", .8, 6), ("P", 2.6, 4.4), ("w", .8, 6), ("L", 2.4, 4), ("w", .8, 5.6)], [("P", 2.4, 4), ("w", .8, 5.6), ("g", 2.6, 4.4), ("w", .8, 6), ("K", 2.6, 4.2), ("w", .8, 6)]), "potions", "Potion", (9.5, 12.5))
etagere("tissus", ([("r", 3, 5), ("u", 3, 5), ("y", 3, 5), ("w", 3, 5)], [("g", 3, 5), ("w", 3, 5), ("P", 3, 5), ("O", 3, 5)]), "tissus", "Fabric", (8, 14.5))
etagere("pain", ([("n", 3.8, 3.2), ("n", 3.8, 3.4), ("n", 3.8, 3)], [("n", 3.8, 3.4), ("n", 3.8, 3), ("n", 3.8, 3.4)]), "pains", "Bread", (8, 14.5))
etagere("fruits", ([("r", 3, 3), ("r", 3, 3.4), ("y", 3, 3), ("y", 2.8, 3.2)], [("g", 3, 3), ("O", 3, 3.4), ("g", 3, 3), ("r", 2.8, 3)]), "fruits", "Fruit", (8, 14.5))
etagere("colis", ([("c", 6, 6), ("c", 6.4, 5)], [("c", 4, 5), ("s", 4, 6), ("c", 4, 4.6)]), "colis", "Parcel", (8, 14.5))
for n, a, b_, fr, en in (("pomme", "r", "r", "pommes", "Apple"), ("citron", "y", "y", "citrons", "Lemon"), ("legume", "g", "O", "légumes", "Vegetable"), ("pain", "n", "n", "pains", "Bread")):
    meuble("presentoir_"+n, "b 0 0 8 16 10 16;b 0 0 1 16 4 8;s 0 10 8 1 13 16;s 15 10 8 16 13 16;s 0 10 15 16 14 16;s 0 10 7.4 16 12 8.4;s 0 4 1 1 7 8;s 15 4 1 16 7 8;s 0 4 .4 16 6 1.4;"+";".join(f"{(a, b_)[(i+j) % 2]} {1.4+i*4.5:.1f} {y} {z} {5.2+i*4.5:.1f} {y+2.6+((i*7+j*3) % 3)*.4:.1f} {z+3}" for i in range(3) for j, (y, z) in enumerate(((10, 8.7), (10, 11.9), (4, 1.6), (4, 4.8)))), "Présentoir : "+fr, en+" Stand", bx=[[0, 0, 1, 16, 7, 8], [0, 0, 8, 16, 13, 16]])
meuble("plante_haute", "t 4 0 4 12 8 12;d 5 8 5 11 8.5 11;b 7 8 7 9 20 9;v 3 12 3 13 21 13;v 5 20 5 12 29 12;v 1 14 6 4 19 10;v 12 15 5 15 20 9", "Plante en pot", "Potted Shrub", "grass", bx=[[4, 0, 4, 12, 16, 12]])
meuble("herbes", "s 0 15 7 16 16 9;v 1.5 6 6 4.5 15 10;P 6 5 6.5 8.5 10 9.5;v 6.4 10 7 8.1 15 9;y 10 6 6.5 12 9 9.5;v 10.2 9 7 11.8 15 9;v 13 7 6 15.2 15 10", "Herbes qui sèchent", "Drying Herbs", "grass", True)
meuble("suspension", "s 7.6 11 7.6 8.4 16 8.4;t 5 6 5 11 11 11;v 3 8 3 13 13 13;v 2 1 6 5 9 10;v 11 3 5 14 9 9;v 6 0 11 10 8 14", "Plante suspendue", "Hanging Plant", "grass", True)
meuble("cannes", "f 0 11 14 16 12.5 16;f 0 3 14 16 4.5 16;c 2 0 13.2 3 16 14;c 6 0 13.2 7 16 14;c 10 1 13.2 11 16 14;w 13 5 13 15 11 14;m 13.6 4 13.2 14.2 5 13.8", "Cannes à pêche", "Fishing Rods", mur=True)
meuble("cadre_hache", "f 1 1 15 15 15 16;q 2.5 2.5 14.6 13.5 13.5 15;s 7.4 3.5 13.8 8.6 12.5 14.6;m 4 8.5 13.6 7.4 12 14.7;m 8.6 9.5 13.7 10 11.5 14.6", "Hache encadrée", "Framed Axe", mur=True)
meuble("rouleaux", "r 1 0 2 5 14 6;u 6 0 3 10 12 7;y 11 0 2 15 15 6;w 2 0 8 6 13 12;g 8 0 9 12 14 13;f 0 0 0 16 1 16", "Rouleaux de tissu", "Fabric Rolls", "wool", bx=[[0, 0, 0, 16, 14, 14]])
meuble("colis", "c 1 0 3 10 8 12;s 5 0 2.8 6 8.2 12.2;c 9 0 8 15.5 6 15;c 3 8 5 11 13.5 12;s 6.5 8 4.8 7.5 13.7 12.2", "Pile de colis", "Parcels", bx=[[1, 0, 3, 15, 13, 15]])
meuble("panier_ble", "s 2 0 2 14 9 14;"+";".join(f"h {3+i*3} 9 {3+j*3+i%2} {5+i*3} {14+(i*2+j)%4} {5+j*3+i%2}" for i in range(4) for j in range(3)), "Panier de blé", "Wheat Basket", "grass", bx=[[2, 0, 2, 14, 12, 14]])
def cadre(f):
    def g(r): o = f(r); w = bois((96, 62, 32), 4)(r); m = (X < 1) | (X > 14) | (Y < 2) | (Y > 13); o[m] = w[m]; o[..., 3] = np.where((Y < 1) | (Y > 14), 0, 255); return o
    return g
def paysage(r): o = img((150, 200, 236), 1+.05*r.random((16, 16))); h = 8+np.round(1.6*np.sin(X[0]/2.4)).astype(int); o[Y >= h[None, :]] = (96, 150, 70, 255); o[(Y > 10) & (X > 5) & (X < 11)] = (72, 130, 190, 255); o[(Y == 4) & (X > 9) & (X < 13)] = (250, 250, 250, 255); return o
def marine(r): o = img((236, 206, 150), 1+.05*r.random((16, 16))); o[Y > 8] = (52, 104, 158, 255); o[(X > 5) & (X < 11) & (Y == 9)] = (90, 56, 30, 255); o[(X == 8) & (Y > 3) & (Y < 9)] = (70, 44, 24, 255); o[(X > 8) & (X < 9+(Y-3)*.8) & (Y > 3) & (Y < 8)] = (246, 246, 240, 255); return o
def bouquet(r):
    o = img((222, 208, 176), 1+.05*r.random((16, 16))); o[(X > 5) & (X < 10) & (Y > 9)] = (110, 140, 180, 255)
    for x, y, c in ((5, 6, (210, 70, 80)), (8, 4, (236, 170, 60)), (10, 7, (200, 100, 180)), (7, 7, (240, 240, 240))): o[y:y+3, x:x+3] = (*c, 255); o[y+1, x+1] = (250, 220, 90, 255)
    return o
for n, f, fr, en in (("paysage", paysage, "Tableau : paysage", "Landscape Painting"), ("marine", marine, "Tableau : marine", "Seascape Painting"), ("bouquet", bouquet, "Tableau : bouquet", "Bouquet Painting")): add("tableau_"+n, "panneau", cadre(f), fr, en, "wood", .3, tool="axe")
def carte(side):
    def f(r):
        r = np.random.default_rng(5); XX = X+16*side; n = lambda x, y: np.sin(x/3.1+1)+np.sin(y/2.3+x/6)+np.sin((x+y)/4.2); terre_ = n(XX, Y) > .55; o = img((126, 176, 196), .96+.06*r.random((16, 16))); o[terre_] = (214, 190, 124, 255); o[terre_ & (n(XX, Y) > 1.3)] = (150, 170, 90, 255); o[(XX+Y*2) % 13 == 0, :3] *= .9
        e = (XX < 1) | (XX > 30) | (Y < 1) | (Y > 14); o[e] = (104, 68, 36, 255); o[(XX == 9) & (Y == 6)] = (190, 40, 40, 255); o[(XX == 22) & (Y == 10)] = (190, 40, 40, 255); return o
    return f
add("carte_g", "panneau", carte(0), "Carte murale (gauche)", "Wall Map (Left)", "wool", .3, tool="hoe"); add("carte_d", "panneau", carte(1), "Carte murale (droite)", "Wall Map (Right)", "wool", .3, tool="hoe")
def tenture(fond, trait, plan):
    def f(r):
        o = np.zeros((32, 32, 4)); yy, xx = np.mgrid[0:32, 0:32]; m = (xx < 16) & (yy < 28-np.abs(xx-7.5)*.5); o[m, :3] = np.array(fond)*(.92+.12*r.random((32, 32, 1)))[m]; o[m, 3] = 255; e = m & ((xx < 1) | (xx > 14) | (yy < 1)); o[e, :3] = trait
        for y, l in enumerate(plan.split("|")):
            for x, q in enumerate(l):
                if q == "#": o[6+y, 3+x] = (*trait, 255)
        return o
    return f
TENT = {"ancre": ((44, 72, 140), (240, 236, 224), "Tenture à l'ancre", "Anchor Tapestry", "....##....|...#..#...|....##....|.########.|....##....|....##....|#...##...#|##..##..##|.########.|...####..."),
 "laurier": ((38, 62, 128), (226, 184, 80), "Tenture au laurier", "Laurel Tapestry", "..#....#..|.##....##.|##......##|#.#....#.#|##......##|#.#....#.#|##......##|.##....##.|..######..|....##...."),
 "rosace": ((98, 64, 142), (226, 214, 238), "Tenture à la rosace", "Rosette Tapestry", "....##....|.#..##..#.|..#.##.#..|...####...|####..####|####..####|...####...|..#.##.#..|.#..##..#.|....##...."),
 "chope": ((164, 38, 40), (240, 228, 196), "Tenture à la chope", "Mug Tapestry", ".######...|.######...|.########.|.######.#.|.######.#.|.######.#.|.########.|.######...|.######..."),
 "epees": ((158, 34, 38), (232, 232, 236), "Tenture aux épées", "Swords Tapestry", "#........#|##......##|.##....##.|..##..##..|...####...|...####...|..##..##..|###....###|.##....##.|#........#")}
for n, (a, b_, fr, en, plan) in TENT.items(): add("tenture_"+n, "tenture", tenture(a, b_, plan), fr, en, "wool", .3, tool="hoe")
add("pain_mat", "texture", pain_mat, "", ""); add("papier", "texture", papier, "", "")

def el(a, b, faces, **k): return {"from": a, "to": b, "faces": {f: {"texture": t, **({"uv": u} if u else {})} for f, t, u in faces}, **k}
# --- la place du milieu : panneaux a fleches (toit, poteaux, planches peintes) et la grande carte de l'ile
GRAND = {k: v.split("/") for k, v in dict(A="01110/10001/10001/11111/10001/10001/10001", B="11110/10001/10001/11110/10001/10001/11110", C="01111/10000/10000/10000/10000/10000/01111", D="11110/10001/10001/10001/10001/10001/11110", E="11111/10000/10000/11110/10000/10000/11111", H="10001/10001/10001/11111/10001/10001/10001",
    I="111/010/010/010/010/010/111", L="10000/10000/10000/10000/10000/10000/11111", M="10001/11011/10101/10101/10001/10001/10001", N="10001/11001/10101/10011/10001/10001/10001", O="01110/10001/10001/10001/10001/10001/01110", P="11110/10001/10001/11110/10000/10000/10000", R="11110/10001/10001/11110/10100/10010/10001",
    S="01111/10000/10000/01110/00001/00001/11110", T="11111/00100/00100/00100/00100/00100/00100", U="10001/10001/10001/10001/10001/10001/01110").items()} | {"'": ["1", "1", "0", "0", "0", "0", "0"], " ": ["00"]*7}
def ecrit(o, x, y, mot, c, f=GRAND, gras=False, haut=1):
    """Ecrit un mot en pixels ; haut : lignes doublees pour des lettres elancees."""
    for l in mot:
        accent = l == "É"; g = f["E" if accent else l]; rows = [r for i, r in enumerate(g) for _ in range(2 if haut > 1 and i in (1, 2, 4, 5) else 1)]
        for j, r in enumerate(rows):
            for i, q in enumerate(r):
                if q == "1": o[y+j, x+i:x+i+1+gras, :3] = c
        if accent: o[y-3, x+3:x+5, :3] = c; o[y-2, x+2:x+4, :3] = c
        x += len(g[0])+1+gras
    return x
def large(mot, f=GRAND, gras=False): return sum(len(f["E" if l == "É" else l][0])+1+gras for l in mot)-1
ICONES = {"bateau": ".......#......|.......##.....|.....#.###....|....##.####...|...###.#####..|..####.######.|.#####.######.|.......#......|##############|.############.|..##########..", "etal": ".############.|.##.##.##.##..|###.##.##.###.|###.##.##.###.|.#..........#.|.#..........#.|.#.########.#.|.############.|.############.|.############.|.############.",
    "moulin": "##.........##.|.##.......##..|..##.....##...|...##.#.##....|....#####.....|.....###......|...##.#.##....|..##.###.##...|.##..###..##..|##..#####..##.|....##.##.....", "colline": "......#.......|.....###......|....#####.....|...#######....|....#...#.....|....#.#.#.....|...#######....|..#########...|.###########..|#############.|##############", "ponton": "......##......|.....#..#.....|......##......|......##......|...########...|......##......|......##......|#.....##.....#|##....##....##|.###..##..###.|...########..."}
DEST = {"port": ("PORT", (168, 48, 42), "bateau", "le port", "Harbour"), "marche": ("MARCHÉ", (46, 90, 148), "etal", "le marché", "Market"), "moulins": ("MOULINS", (84, 116, 46), "moulin", "les moulins", "Windmills"), "collines": ("COLLINES", (112, 66, 134), "colline", "les collines", "Hills"), "ponton": ("PONTON", (190, 122, 40), "ponton", "le ponton", "Pier")}
CREME = np.array((246, 230, 190))
def silhouette(sens):
    """Pour chaque colonne (96 pixels), la demi-hauteur de la planche : pointe a droite, a gauche, ou coins coupes."""
    q = np.zeros(96, int); x = np.arange(96); q[4:92] = 13
    for i in range(3): q[4+i*2:6+i*2] = q[90-i*2:92-i*2] = 9+i*2 if i else 9
    if sens in "gd":
        q[76:92] = 13-2*((x[76:92]-76)//2+1)+2; q[92:96] = 0
        q[4:6] = 11; q[6:8] = 13
        if sens == "g": q = q[::-1].copy()
    return np.maximum(q, 0)
def planche(d, sens):
    mot, c, ic, *_ = DEST[d]; r = rng(d+sens); o = np.zeros((32, 96, 4)); o[..., :3] = np.array(c)*.6; o[..., 3] = 255; q = silhouette(sens); y, x = np.mgrid[0:32, 0:96]; g = np.repeat(r.random((32, 24)), 4, 1)
    dedans = np.abs(y-15.5) < q[None, :]; o[dedans, :3] = (np.array(c)*(.9+.14*g+.06*r.random((32, 96)))[..., None])[dedans]
    def recule(n): m = dedans.copy(); [m.__iand__(np.roll(dedans, s, a)) for a in (0, 1) for s in (-n, n)]; m &= np.roll(np.roll(dedans, n, 0), n, 1) & np.roll(np.roll(dedans, -n, 0), n, 1) & np.roll(np.roll(dedans, n, 0), -n, 1) & np.roll(np.roll(dedans, -n, 0), -n, 1); return m
    o[recule(2) & ~recule(3), :3] = CREME*.95
    fin = len(mot) > 6; w = large(mot, gras=not fin); lx = 18+w+(14 if sens in "gd" else 12); x0 = (96-lx)//2+(-1 if sens == "d" else 0); fl = np.zeros((11, 11), bool); fl[5, :] = fl[4, :] = True
    for i in range(5): fl[4-i, 10-i] = fl[5+i, 10-i] = fl[4-i, max(0, 9-i)] = fl[5+i, max(0, 9-i)] = True
    if sens == "g": fl = fl[:, ::-1]
    if sens == "h": fl = np.rot90(fl)
    if sens == "b": fl = np.rot90(fl, 3)
    xi, xt, xf = (x0+15, x0+33, x0) if sens == "g" else (x0, x0+18, x0+18+w+3)
    for dy, col in ((1, np.array(c)*.5), (0, CREME)):
        for j, l in enumerate(ICONES[ic].split("|")):
            for i, k in enumerate(l):
                if k == "#": o[10+j+dy, xi+i, :3] = col
        ecrit(o, xt, 10+dy, mot, col, gras=not fin, haut=2); m = np.argwhere(fl); o[10+m[:, 0]+dy, xf+m[:, 1], :3] = col
    o[:2, :, :3] = np.array(c)*.62; return o
def fleche(d, sens, i):
    """Un tiers de planche : fond de bois clair et planche peinte en relief."""
    q = silhouette(sens)[i*32:i*32+32]; E = [el([0, 0, 8], [16, 16, 11], [("north", "#w", [0, 0, 16, 16]), ("south", "#b", [0, 0, 16, 16]), ("up", "#b", [0, 0, 16, 3]), ("down", "#b", [0, 0, 16, 3])])]; a = 0
    while a < 32:
        b = a
        while b < 32 and q[b] == q[a]: b += 1
        if q[a]: h = q[a]/2; x0, x1, y0, y1 = 16-b/2, 16-a/2, 8-h, 8+h; s = [0, 0, 8, .9]; E.append(el([x0, y0, 5.5], [x1, y1, 8], [("north", "#t", [a/2, 16-y1, b/2, 16-y0]), ("up", "#t", s), ("down", "#t", s)]+([("east", "#t", s)] if a == 0 and i == 0 or a and q[a-1] < q[a] else [])+([("west", "#t", s)] if b == 32 and i == 2 or b < 32 and q[b] < q[a] else [])))
        a = b
    return E
add("bardeau", "texture", briques((142, 84, 54), 2, .66, .12), "", ""); add("panneau_fond", "texture", lambda r: img((226, 206, 164), .94+.06*soft(r, 4)+.05*np.repeat(r.random((16, 4)), 4, 1)), "", "")
for cote, a, b in (("gauche", 0, 9), ("droite", 7, 16)):
    f2, e2 = f" ({cote})", " (Left)" if a == 0 else " (Right)"; g = a == 0; bord = lambda n: (0, 16+n) if g else (-n, 16)
    meuble("panneau_pied_"+cote, f"X {a-1 if a else 0} 0 2 {b if a else b+1} 7 14;k {a} 7 4 {b} 16 12;s {a-.6 if a else 0} 10 3.4 {b if a else b+.6} 15 12.6;f {a+3} 11.5 3 {a+6} 13.5 3.5", "Pied de panneau"+f2, "Signboard Foot"+e2, bx=[[a, 0, 3, b, 16, 13]], hard=1.5)
    meuble("panneau_poteau_"+cote, f"k {a} 0 4 {b} 16 12", "Poteau de panneau"+f2, "Signboard Post"+e2, bx=[[a, 0, 4, b, 16, 12]], hard=1.5)
    t = [bord(n) for n in (8, 5, 2)]; meuble("panneau_toit_"+cote, f"k {a} -6 4 {b} 3 12;s {a-.6 if a else 0} -5 2.4 {b if a else b+.6} -1 13.6;s {a+1} -1 0 {b-1} 3 16;f 0 0 5 16 3 11;B {t[0][0]} 3 -3 {t[0][1]} 7 19;B {t[1][0]} 7 0 {t[1][1]} 11 16;B {t[2][0]} 11 3 {t[2][1]} 15 13", "Bout de toit de panneau"+f2, "Signboard Roof End"+e2, bx=[[0, 0, 0, 16, 15, 16]], hard=1.5)
meuble("panneau_traverse", "k 0 11 5 16 16 11", "Traverse de panneau", "Signboard Rail", bx=[[0, 11, 5, 16, 16, 11]], hard=1.5)
meuble("panneau_toit", "f 0 0 5 16 3 11;s 5 -1 1 11 3 15;B 0 3 -3 16 7 19;B 0 7 0 16 11 16;B 0 11 3 16 15 13", "Toit de panneau", "Signboard Roof", bx=[[0, 0, 0, 16, 15, 16]], hard=1.5)
for d, senses in (("marche", "gd"), ("port", "gd"), ("moulins", "gd"), ("collines", "gd"), ("ponton", "gdhb")):
    for q in senses:
        for i in range(3): add(f"fleche_{d}_{q}{i}", "planche", (lambda d, q, i: lambda r: planche(d, q)[:, i*32:i*32+32])(d, q, i), f"Panneau : {DEST[d][3]} ({ {'g': 'gauche', 'd': 'droite', 'h': 'tout droit', 'b': 'derrière'}[q]}, {i+1}/3)", f"Sign: {DEST[d][4]} ({ {'g': 'left', 'd': 'right', 'h': 'ahead', 'b': 'behind'}[q]}, {i+1}/3)", "wood", 1.5, light=5, tool="axe", els=fleche(d, q, i), bx=[[0, 0, 5, 16, 16, 11]])

exec(open("tools/ile0_manoir.py", encoding="utf-8").read())  # les blocs du manoir
exec(open("tools/ile11_blocs.py", encoding="utf-8").read())  # les blocs d'Elyshimasi
exec(open("tools/ile11_blocs2.py", encoding="utf-8").read())  # Elyshimasi : les modeles en relief
exec(open("tools/ile11_blocs3.py", encoding="utf-8").read())  # Elyshimasi : les grottes
exec(open("tools/ile11_blocs4.py", encoding="utf-8").read())  # Elyshimasi : la cite eteinte
exec(open("tools/ile11_vitres.py", encoding="utf-8").read())  # Elyshimasi : les fenetres et les vitraux
exec(open("tools/ile11_scene.py", encoding="utf-8").read())  # Elyshimasi : la scene du theatre
exec(open("tools/ile23_blocs.py", encoding="utf-8").read())  # l'ile d'automne : ses blocs et ses objets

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
ALLF = ("north", "south", "east", "west", "up", "down")
def box(a, b, t="#t"): return el(a, b, [(f, t, None) for f in ALLF])
def boxes(name):
    if "bx" in C[name]: return C[name]["bx"]
    if "el" in C[name]:
        q = [e[1] for e in paves(C[name]["el"])]; return [[max(0, min(e[0] for e in q)), max(0, min(e[1] for e in q)), max(0, min(e[2] for e in q)), min(16, max(e[3] for e in q)), min(16, max(e[4] for e in q)), min(16, max(e[5] for e in q))]]
    return formes(name)
def formes(name):  # la forme de chaque bloc, en seiziemes, tourne vers le nord
    return {"panneau": [[0, 0, 14.5, 16, 16, 15.5]], "vitre": [[0, 0, 7, 16, 16, 9]], "jardiniere": [[0, 0, 7, 16, 7, 16]], "table": [[0, 13, 0, 16, 16, 16], [6, 0, 6, 10, 13, 10]], "tenture": [[1, 0, 15, 15, 16, 16]], "enseigne": [[7, 1, 2, 9, 13, 14]], "tonneau": [[1, 0, 1, 15, 10, 15]], "plante": [[2, 0, 2, 14, 14, 14]], "sac": [[2, 0, 3, 14, 11, 13], [5, 11, 6, 11, 14, 10]], "tabouret": [[2, 8, 2, 14, 10, 14], [3, 0, 3, 5, 8, 5], [11, 0, 3, 13, 8, 5], [3, 0, 11, 5, 8, 13], [11, 0, 11, 13, 8, 13]]}.get(C[name]["kind"], [[0, 0, 0, 16, 16, 16]])
def names(b): return [b["name"]]+([b["name"]+"_escalier", b["name"]+"_dalle"] if b["kind"] == "plein" else [])
def au_hasard(v, noms):
    """Chaque etat devient une liste de modeles : le jeu en tire un par bloc."""
    return {k: [{**e, "model": e["model"].replace(noms[0], q, 1)} for q in noms] for k, e in v.items()}
def coupe(profil, forme):
    """Les paves d'un escalier sur mesure, qui monte vers l'est ; profil : (bas, haut, recul)."""
    o = []
    for y0, y1, x in profil:
        if forme == "straight": o.append([x, y0, 0, 16, y1, 16])
        elif forme == "outer": o.append([x, y0, x, 16, y1, 16])
        else: o += [[x, y0, 0, 16, y1, 16], [0, y0, x, max(x, 0), y1, 16]] if x > 0 else [[min(x, 0), y0, min(x, 0), 16, y1, 16]]
    return o
def sur_mesure(n, b, M):
    bas, haut, dessus = b["profil"]; noms = [n]+[f"{n}_v{i}" for i in range(2, b.get("variantes", 1)+1)]; v = {}; Y_ = {"east": 0, "south": 90, "west": 180, "north": 270}
    for nm in noms:
        for half, pr in (("bas", bas), ("haut", haut)):
            for forme in ("straight", "outer", "inner"):
                E = []
                for q in coupe(pr, forme):
                    fs = {}
                    for f in ALLF:
                        if f in ("east", "south") and (forme != "straight" or f == "east") and q[3 if f == "east" else 5] >= 16: fs[f] = {"texture": "#t", "cullface": f}
                        else: fs[f] = {"texture": "#d" if f == "up" and dessus else "#t"}
                        if q[0] < 0 or q[2] < 0:  # les faces qui debordent prennent un morceau de texture sans sortir de l'image
                            w = [max(0, q[2]), 16-q[4], min(16, q[5]), 16-q[1]] if f in ("east", "west") else [max(0, q[0]), 16-q[4], min(16, q[3]), 16-q[1]] if f in ("north", "south") else [max(0, q[0]), max(0, q[2]), min(16, q[3]), min(16, q[5])]; fs[f]["uv"] = w
                    E.append({"from": q[:3], "to": q[3:], "faces": fs})
                dump(M+f"{nm}_escalier_{half}_{forme}.json", {"parent": "minecraft:block/stairs", "textures": {"t": ID+"block/ville/"+nm, "d": ID+"block/ville/"+(dessus or nm), "particle": ID+"block/ville/"+nm}, "elements": E})
    for f, y0 in Y_.items():
        for half, h in (("bottom", "bas"), ("top", "haut")):
            for shape in ("straight", "outer_right", "outer_left", "inner_right", "inner_left"):
                y = (y0-(90 if shape.endswith("left") else 0)) % 360; v[f"facing={f},half={half},shape={shape}"] = [{"model": ID+f"block/ville/{nm}_escalier_{h}_{shape.split('_')[0]}", **({"y": y} if y else {})} for nm in noms]
    dump(A+f"blockstates/{n}_escalier.json", {"variants": v}); dump(A+f"models/item/{n}_escalier.json", {"parent": ID+f"block/ville/{n}_escalier_bas_straight"})
def porte3d(n, M):
    """Une porte haute de trois blocs (le haut deborde au-dessus), panneaux, ferrures et anneau en relief ; la charniere est en z = 0 (g) ou z = 16 (d)."""
    tx = {"b": ID+"block/ville/"+n, "f": "minecraft:block/dark_oak_planks", "m": ID+"block/ville/acier_noir", "g": ID+"block/ville/laiton", "l": ID+"block/ville/lueur", "particle": ID+"block/ville/"+n}
    for sens in "gd":
        z = (lambda a, b: (a, b)) if sens == "g" else (lambda a, b: (16-b, 16-a))
        for part, H_ in (("bas", 16), ("haut", 32)):
            q = [("b", .8, 0, 0, 2.6, H_, 16)]
            for a, b in ((0, 2), (14, 16), (7.3, 8.7)): q.append(("f", 0, 0, *z(a, b)[:1], 3.4, H_, z(a, b)[1]))
            for y0, y1 in (((0, 2.4), (13, 16)) if part == "bas" else ((12, 14.4), (29.6, 32))): q.append(("f", .1, y0, 0, 3.3, y1, 16))
            for y in ((5, 6.6),) if part == "bas" else ((4, 5.6), (22, 23.6)): a, b = z(0, 12); q.append(("m", -.3, y[0], a, 3.7, y[1], b))
            if part == "haut": a, b = z(12, 15); q += [("g", -.8, 0, a, 4.2, 3, b)]; [q.append(("l", .4, 24.6, *z(u, w)[:1], 3., 28.8, z(u, w)[1])) for u, w in ((2.6, 6.8), (9.2, 13.4))]
            E = [{"from": [x0, y0, a], "to": [x1, y1, b], "faces": {f: {"texture": "#"+m, "uv": [round(v, 2) for v in ((min(a, b) % 16, 16-min(16, (y1-1) % 16+1), min(16, a % 16+min(16-a % 16, b-a)), 16) if f in ("east", "west") else (0, 0, min(16, max(1, x1-x0)), min(16, max(1, y1-y0))) if f in ("north", "south") else (0, 0, 3, min(16, max(1, b-a))))]} for f in ALLF}} for m, x0, y0, a, x1, y1, b in q]; dump(M+f"{n}_{part}_{sens}.json", {"parent": "minecraft:block/block", "textures": tx, "elements": E, "render_type": "minecraft:cutout"})
    v = {}
    for f, y0 in {"east": 0, "south": 90, "west": 180, "north": 270}.items():
        for half, part in (("lower", "bas"), ("upper", "haut")):
            for hinge in ("left", "right"):
                for o in (False, True): y = (y0+((90 if hinge == "left" else 270) if o else 0)) % 360; s = "g" if (hinge == "left") != o else "d"; v[f"facing={f},half={half},hinge={hinge},open={str(o).lower()}"] = {"model": ID+f"block/ville/{n}_{part}_{s}", **({"y": y} if y else {})}
    dump(A+f"blockstates/{n}.json", {"variants": v})
def elements(b, tx, E, autre={}):
    """Les petits paves d'un meuble."""
    for m, q, rot in paves(b["el"]):
        m = autre.get(m, m)
        tx[m] = mat(m); fs = {}
        for f, (i, j) in {"north": (0, 1), "south": (0, 1), "east": (2, 1), "west": (2, 1), "up": (0, 2), "down": (0, 2)}.items():
            if f == "down" and (q[1] <= 0 or b.get("leger")): continue
            u0 = (q[i]*7.3+q[1]*3) % 4; v0 = (q[j]*5.1+q[0]) % 4; a, c = min(12, max(.5, q[i+3]-q[i])), min(12, max(.5, q[j+3]-q[j])); fs[f] = {"texture": "#"+m, "uv": [round(v, 2) for v in (u0, v0, u0+a, v0+c)]}
            if f == "south" and q[5] >= 16: fs[f]["cullface"] = "south"   # le dos : cache par le mur ; sans mur derriere, on le voit
        e = {"from": q[:3], "to": q[3:], "faces": fs}
        if m in (*globals().get("BRILLE", ()), "BR"): e["neoforge_data"] = {"block_light": 15, "sky_light": 15}
        if b.get("uvpos"): fs["north"]["uv"] = [16-q[3], 16-q[4], 16-q[0], 16-q[1]]
        if rot and float(rot[1]): e["rotation"] = {"origin": [8, 10, 8], "axis": rot[0], "angle": float(rot[1])}
        E.append(e)
def touffes(L):
    """Un cube de feuilles et ses touffes ; tout ce qui sort par une face disparait quand cette face touche d'autres feuilles."""
    E = [{"from": [0, 0, 0], "to": [16, 16, 16], "faces": {f: {"texture": "#all", "cullface": f} for f in ALLF}}]; opp = {"up": "down", "down": "up", "north": "south", "south": "north", "east": "west", "west": "east"}
    for f, a, b, u, v, e in L:
        q = {"up": (a, 16, b, a+u, 16+e, b+v), "down": (a, -e, b, a+u, 0, b+v), "north": (a, b, -e, a+u, b+v, 0), "south": (a, b, 16, a+u, b+v, 16+e), "west": (-e, a, b, 0, a+u, b+v), "east": (16, a, b, 16+e, a+u, b+v)}[f]; u0, v0 = min(a, 16-u), min(b, 16-v)
        E.append({"from": [round(k, 1) for k in q[:3]], "to": [round(k, 1) for k in q[3:]], "faces": {g: {"texture": "#all", "cullface": f, "uv": [round(k, 1) for k in ((u0, v0, u0+u, v0+v) if g == f else (u0, v0, u0+max(u, v), v0+e))]} for g in ALLF if g != opp[f]}})
    return E
SUITE = globals().get('SUITE', [])   # ce qu'un fichier de blocs veut ecrire lui-meme, a la fin
def main():
    fr, en, out, tools = {}, {}, [], {}
    for b in C.values():
        n, k = b["name"], b["kind"]; t = ID+"block/ville/"+n; M = A+"models/block/ville/"; b["tex"] and png(n, b["tex"](rng(n)))
        if b.get("anim"): dump(A+f"textures/block/ville/{n}.png.mcmeta", {"animation": {"frametime": b["anim"], "interpolate": True}})
        if k == "texture": continue
        fr["block.onepiecemod."+n], en["block.onepiecemod."+n] = b["fr"], b["en"]; item = {"parent": t}; cut = {"render_type": "minecraft:cutout"}
        if k == "porte": porte3d(n, M); item = {"parent": "minecraft:item/generated", "textures": {"layer0": t}}
        elif k == "plein":
            dump(M+n+".json", {"parent": "minecraft:block/cube_all", "textures": {"all": t}}); s = {"textures": {"bottom": t, "top": t, "side": t}}
            for suf, p in (("_escalier", "stairs"), ("_escalier_inner", "inner_stairs"), ("_escalier_outer", "outer_stairs"), ("_dalle", "slab"), ("_dalle_top", "slab_top")): dump(M+n+suf+".json", {"parent": "minecraft:block/"+p, **s})
            dump(A+f"blockstates/{n}.json", {"variants": {"": {"model": t}}}); dump(A+f"blockstates/{n}_escalier.json", {"variants": stairs(n+"_escalier")}); dump(A+f"blockstates/{n}_dalle.json", {"variants": {"type=bottom": {"model": t+"_dalle"}, "type=top": {"model": t+"_dalle_top"}, "type=double": {"model": t}}})
            for suf, f, e in (("_escalier", "Escalier : ", " Stairs"), ("_dalle", "Dalle : ", " Slab")): dump(A+f"models/item/{n+suf}.json", {"parent": t+suf}); fr["block.onepiecemod."+n+suf], en["block.onepiecemod."+n+suf] = f+b["fr"].lower(), b["en"]+e
            if "roche" in b: dump(M+n+".json", {"parent": "minecraft:block/block", "loader": ID+"feuillage", "cases": 12, "style": "roche", "pepites": b["roche"], "relief": b.get("relief", 1.0), "textures": {"all": ID+"block/ville/"+b.get("image", "roche_grand"), "particle": t, "or": ID+"block/ville/or_poli", "gangue": ID+"block/ville/gangue_or"}})
            if b.get("ecorce"): dump(M+n+".json", {"parent": "minecraft:block/block", "loader": ID+"feuillage", "cases": 8, "axe": b["ecorce"], **({"relief": b["relief"]} if "relief" in b else {}), "textures": {"all": ID+f"block/ville/{b.get('image', 'ecorce_colosse')}_grand", "couche": ID+f"block/ville/{b.get('image', 'ecorce_colosse')}_couche_grand", "particle": t}})
            if b.get("continu"): dump(M+n+".json", {"parent": "minecraft:block/block", "loader": ID+"continu", "cases": b["continu"], "textures": {"all": ID+f"block/ville/{b.get('image', n)}_grand", "particle": t}})
            if b.get("variantes"):
                noms = [n]+[f"{n}_v{i}" for i in range(2, b["variantes"]+1)]; dump(A+f"blockstates/{n}.json", {"variants": {"": [{"model": ID+"block/ville/"+q} for q in noms]}})
                for q in noms[1:]:
                    tq = ID+"block/ville/"+q; dump(M+q+".json", {"parent": "minecraft:block/cube_all", "textures": {"all": tq}})
                    if not b.get("profil"): [dump(M+q+suf+".json", {"parent": "minecraft:block/"+p, "textures": {"bottom": tq, "top": tq, "side": tq}}) for suf, p in (("_dalle", "slab"), ("_dalle_top", "slab_top"))]
                if not b.get("profil"): dump(A+f"blockstates/{n}_dalle.json", {"variants": {f"type={u}": [{"model": ID+"block/ville/"+q+suf} for q in noms] for u, suf in (("bottom", "_dalle"), ("top", "_dalle_top"), ("double", ""))}})
            if b.get("mur"):   # le mur de vraies pierres : une image de 8 blocs, et ses pierres en relief
                dump(M+n+".json", {"parent": "minecraft:block/block", "loader": ID+"feuillage", "cases": (b["mur"]+(8,))[2], "pierres": [list(map(int, q)) for q in b["mur"][1]], **({"ombre": b["mur"][3]} if len(b["mur"]) > 3 else {}), "textures": {"all": ID+"block/ville/"+b["mur"][0], "particle": t}}); dump(A+f"blockstates/{n}.json", {"variants": {"": {"model": t}}})
                j = json.load(open(A+f"blockstates/{n}_dalle.json")); j["variants"]["type=double"] = {"model": t}; dump(A+f"blockstates/{n}_dalle.json", j)
            if b.get("profil"): sur_mesure(n, b, M)
            if b.get("clair"):   # un bloc qu'on voit au travers (les cristaux)
                for q in os.listdir(M):
                    if q.startswith(n): j = json.load(open(M+q)); j["render_type"] = "minecraft:translucent"; dump(M+q, j)
        elif k in ("cube", "feuilles"): dump(M+n+".json", {"parent": "minecraft:block/cube_all" if k == "cube" else "minecraft:block/leaves", "textures": {"all": t}, **({"render_type": "minecraft:cutout_mipped"} if k == "feuilles" else {})}); dump(A+f"blockstates/{n}.json", {"variants": {"": [{"model": ID+"block/ville/"+q} for q in [n]+[f"{n}_v{i}" for i in range(2, b.get("variantes", 1)+1)]]}}); [dump(M+f"{n}_v{i}.json", {"parent": "minecraft:block/leaves", "textures": {"all": f"{t}_v{i}"}, "render_type": "minecraft:cutout_mipped"}) for i in range(2, b.get("variantes", 1)+1)]; b.get("bosses") and dump(M+n+".json", {"parent": "minecraft:block/block", "textures": {"all": t, "particle": t}, "elements": [box([0, 0, 0], [16, 16, 16], "#all")]+[el(list(q[:3]), list(q[3:]), [(f, "#all", [0, 0, 8, 6]) for f in ALLF]) for q in b["bosses"]], "render_type": "minecraft:cutout_mipped"}); b.get("touffes") is True and dump(M+n+".json", {"parent": "minecraft:block/block", "loader": ID+"feuillage", "cases": 4, "textures": {"all": t+"_grand", "particle": t}}); isinstance(b.get("touffes"), list) and [dump(M+n+q+".json", {"parent": "minecraft:block/block", "textures": {"all": t+q, "particle": t}, "elements": touffes(b["touffes"][i]), "render_type": "minecraft:cutout_mipped"}) for i, q in enumerate([""]+[f"_v{j}" for j in range(2, b["variantes"]+1)])]
        elif k == "caisse":
            c = ID+"block/ville/"+b.get("cote", "caisse"); noms = [""]+[f"_v{i}" for i in range(2, b.get("variantes", 1)+1)]
            for q in noms: dump(M+n+q+".json", {"parent": "minecraft:block/cube_bottom_top", "textures": {"top": t+q, "bottom": ID+"block/ville/"+b.get("fond", "caisse"), "side": c+(q if "cote" in b else "")}})
            dump(A+f"blockstates/{n}.json", {"variants": {"": {"model": t} if len(noms) == 1 else [{"model": t+q} for q in noms]}})
        elif k == "tronc":
            png(n+"_bout", b.get("bout", cerne)(rng(n))); s = {"textures": {"end": t+"_bout", "side": t}}; dump(M+n+".json", {"parent": "minecraft:block/cube_column", **s}); dump(A+f"blockstates/{n}.json", {"variants": {"axis=y": {"model": t}, "axis=x": {"model": t, "x": 90, "y": 90}, "axis=z": {"model": t, "x": 90}}})
            if b.get("vieux"):   # une vieille poutre : sa grande image suit sa place, ses eclats sont en relief
                g_, L_, k_ = b["vieux"]; V_ = {}
                for a_ in "yxz": q_ = n+("" if a_ == "y" else "_"+a_); V_["axis="+a_] = {"model": ID+"block/ville/"+q_}; dump(M+q_+".json", {"parent": "minecraft:block/block", "loader": ID+"feuillage", "cases": k_, "axe": a_, "pierres": [list(map(int, q)) for q in L_], "textures": {"all": ID+f"block/ville/{g_}_grand", "couche": ID+f"block/ville/{g_}_couche_grand", "bout": t+"_bout", "particle": t}})
                dump(A+f"blockstates/{n}.json", {"variants": V_})
        elif k == "face": c = "minecraft:block/spruce_planks"; dump(M+n+".json", {"parent": "minecraft:block/orientable", "textures": {"top": c, "front": t, "side": c}}); dump(A+f"blockstates/{n}.json", {"variants": turned(t)})
        elif k == "moulin": dump(M+n+".json", {"parent": "minecraft:block/cube_all", "textures": {"all": t}}); dump(A+f"blockstates/{n}.json", {"variants": turned(t)})
        elif k == "tenture": dump(M+n+".json", {"parent": "minecraft:block/block", "textures": {"t": t, "particle": t}, "elements": [{"from": [0, -12, 15.4], "to": [16, 16, 15.4], "faces": {"north": {"texture": "#t", "uv": [0, 0, 8, 14]}, "south": {"texture": "#t", "uv": [8, 0, 0, 14]}}}], "ambientocclusion": False, **cut}); dump(A+f"blockstates/{n}.json", {"variants": turned(t)}); item = {"parent": "minecraft:item/generated", "textures": {"layer0": t}}
        elif k == "planche":
            dump(M+n+".json", {"parent": "minecraft:block/block", "textures": {"t": t, "particle": t, "b": "minecraft:block/spruce_planks", "w": ID+"block/ville/panneau_fond"}, "elements": b["els"], **cut}); dump(A+f"blockstates/{n}.json", {"variants": turned(t)})
        elif k == "feu":   # un feu mort et le meme, rallume : la braise a la place du charbon, la flamme de cubes par-dessus
            for allume in (False, True):
                tx, E = {}, []; elements(b, tx, E, {"ch": "BR"} if allume else {}); E += flamme_els(n) if allume else []; tx.update(fx=ID+"block/nature/sc_feu_x", fz=ID+"block/nature/sc_feu_z") if allume else None; tx["particle"] = mat("vz")
                dump(M+n+("_allume" if allume else "")+".json", {"parent": "minecraft:block/block", "textures": tx, "elements": E, "render_type": "minecraft:cutout"})
            dump(A+f"blockstates/{n}.json", {"variants": {f"{q},lit={str(l).lower()}": {**m_, "model": m_["model"]+("_allume" if l else "")} for q, m_ in turned(t).items() for l in (False, True)}}); item = {"parent": t} if b["el"] else {"parent": t+"_allume"}
        elif k == "squelette":   # une sculpture toute prete, dans un seul bloc
            t_ = {"loader": ID+"maille", "maille": n, "render_type": "minecraft:solid", "textures": {"t0": t, "particle": "minecraft:block/bone_block_side"}}; dump(M+n+".json", t_); dump(M+n+"_haut.json", {**t_, "haut": True}); dump(A+f"blockstates/{n}.json", {"multipart": [{"when": {"facing": q.split("=")[1], "tapis": str(h_).lower()}, "apply": {**m_, "model": m_["model"]+("_haut" if h_ else "")}} for q, m_ in turned(t).items() for h_ in (False, True)]+[{"when": {"tapis": "true"}, "apply": {"model": ID+"block/ville/tapis_use_c"}}]})
            item = {**t_, "display": {"gui": {"rotation": [28, 205, 0], "translation": [0, -2.5, 0], "scale": [.40, .40, .40]}, "ground": {"translation": [0, 2, 0], "scale": [.3, .3, .3]}, "fixed": {"scale": [.45, .45, .45]}, **{h_: {"rotation": [60, 200, 0], "translation": [0, 2, 0], "scale": [.28, .28, .28]} for h_ in ("thirdperson_righthand", "thirdperson_lefthand")}, **{h_: {"rotation": [0, 200, 0], "translation": [0, 1, 0], "scale": [.32, .32, .32]} for h_ in ("firstperson_righthand", "firstperson_lefthand")}}}
        elif k == "crochet":   # la clef est a son clou, ou non
            for suf, spec in (("", b["el"]), ("_vide", b["vide"])): tx, E = {}, []; elements({**b, "el": spec}, tx, E); tx["particle"] = next(iter(tx.values())); dump(M+n+suf+".json", {"parent": "minecraft:block/block", "textures": tx, "elements": E, "render_type": "minecraft:cutout"})
            dump(A+f"blockstates/{n}.json", {"variants": {f"{q},lit={str(l).lower()}": {**m_, "model": m_["model"]+("" if l else "_vide")} for q, m_ in turned(t).items() for l in (False, True)}})
        elif k == "coussin":   # la couronne sur son coussin, ou le coussin tout seul
            for suf in ("", "_vide"): tx, E = {}, []; elements(b, tx, E); suf or (tx.update({q_: v_ for q_, v_ in TEX_ROI.items() if "acier" not in q_}), E.extend(paves_roi("couronne", .62, 8, 13.9-95.4*.62, 8))); tx["particle"] = mat("pf"); dump(M+n+suf+".json", {"parent": "minecraft:block/block", "textures": tx, "elements": E, "render_type": "minecraft:cutout"})
            dump(A+f"blockstates/{n}.json", {"variants": {f"{q},lit={str(l).lower()}": {**m_, "model": m_["model"]+("" if l else "_vide")} for q, m_ in turned(t).items() for l in (False, True)}})
        elif k == "nid":   # le gland d'or dans son nid, ou le nid tout seul
            for suf in ("", "_vide"):
                tx, E = {}, []; elements(b, tx, E); [e.update(rotation={"origin": list(o_), "axis": ax_, "angle": an_}) for e, (ax_, an_, o_) in zip(E, b["penche"])]; E = E[:b["garde"]] if suf else E; tx["particle"] = mat("w1"); dump(M+n+suf+".json", {"parent": "minecraft:block/block", "textures": tx, "elements": E, "render_type": "minecraft:cutout"})
            dump(A+f"blockstates/{n}.json", {"variants": {f"{q},lit={str(l).lower()}": {**m_, "model": m_["model"]+("" if l else "_vide")} for q, m_ in turned(t).items() for l in (False, True)}})
        elif k == "autel_coeur":   # un morceau du coeur d'or sur son autel (trois morceaux, trois dessins), ou plus rien
            for j_ in range(4): tx, E = {}, []; elements(b, tx, E); j_ < 3 and (tx.update({"or": ID+"block/ville/or_poli", "braise": ID+"block/ville/coeur_braise"}), E.extend(coeur_pieces(j_, (4, -2, 1)[j_], 14.4 if j_ < 2 else 16.4))); tx["particle"] = mat("pf"); dump(M+n+("_vide" if j_ == 3 else f"_{j_}" if j_ else "")+".json", {"parent": "minecraft:block/block", "textures": tx, "elements": E, "render_type": "minecraft:cutout"})
            dump(A+f"blockstates/{n}.json", {"variants": {f"{q},lit={str(l).lower()},morceau={j_}": {**m_, "model": m_["model"]+((f"_{j_}" if j_ else "") if l else "_vide")} for q, m_ in turned(t).items() for l in (False, True) for j_ in range(3)}})
        elif k == "serrure":   # deux blocs de large : tout le dessin est dans le premier ; de zero a trois clefs
            for c_ in range(4): tx, E = {}, []; elements({**b, "el": ";".join([b["el"]]+b["clefs"][:c_])}, tx, E); tx["particle"] = next(iter(tx.values())); dump(M+n+(f"_{c_}" if c_ else "")+".json", {"parent": "minecraft:block/block", "textures": tx, "elements": E, "render_type": "minecraft:cutout"})
            dump(M+n+"_cote.json", {"parent": "minecraft:block/block", "textures": {"particle": tx["particle"]}, "elements": []}); dump(A+f"blockstates/{n}.json", {"variants": {f"clefs={c_},cote={str(d_).lower()},{q}": {**m_, "model": m_["model"]+("_cote" if d_ else f"_{c_}" if c_ else "")} for q, m_ in turned(t).items() for c_ in range(4) for d_ in (False, True)}}); item = {"parent": t, "display": {"gui": {"rotation": [30, 225, 0], "translation": [2.6, -2, 0], "scale": [.34, .34, .34]}}}
        elif k in ("meuble", "meuble_mur"):
            tx, E = {}, []; elements(b, tx, E); [e.update(rotation={"origin": list(o_), "axis": ax_, "angle": an_}) for e, (ax_, an_, o_) in zip(E, b.get("penche", ()))]
            if n in FLAMMES: E += flamme_els(n); tx.update(fx=ID+"block/nature/sc_feu_x", fz=ID+"block/nature/sc_feu_z")
            for q_ in b.get("cailloux", ()): tx[q_[0]] = mat(q_[0]); q_[0][0] == "L" and tx.__setitem__("D"+q_[0][1], mat("D"+q_[0][1]))
            tx["particle"] = next(iter(tx.values())); dump(M+n+".json", {"parent": "minecraft:block/block", "textures": tx, "elements": E, "render_type": b.get("rendu", "minecraft:cutout"), **({"loader": ID+"cailloux", "cailloux": b["cailloux"]} if b.get("cailloux") else {})}); dump(A+f"blockstates/{n}.json", {"variants": turned(t)})
            if b.get("formes"):   # plusieurs formes du meme objet, prises au hasard de la place
                V_ = {q_: [] for q_ in turned(t)}
                for i_, (el_, poids) in enumerate(b["formes"]):
                    tx, E = {}, []; elements({**b, "el": el_}, tx, E); tx["particle"] = next(iter(tx.values())); q2 = n+(f"_f{i_}" if i_ else ""); dump(M+q2+".json", {"parent": "minecraft:block/block", "textures": tx, "elements": E, "render_type": b.get("rendu", "minecraft:cutout"), **({"loader": ID+"rouille", "famille": b["rouille"]} if b.get("rouille") else {})})
                    [V_[q_].append({**e, "model": ID+"block/ville/"+q2, "weight": poids}) for q_, e in turned(t).items()]
                dump(A+f"blockstates/{n}.json", {"variants": V_})
            elif b.get("rouille"):   # la rouille monte en degrade sur toute la hauteur (client/Vegetation.java, « rouille »)
                j_ = json.load(open(M+n+".json")); dump(M+n+".json", {**j_, "loader": ID+"rouille", "famille": b["rouille"]})
        elif k == "rail":
            tx, M_ = paves_rail(); [dump(M+n+q+".json", {"parent": "minecraft:block/block", "textures": {**tx, "particle": tx["b"]}, "elements": E, "ambientocclusion": False}) for q, E in M_.items()]; v = lambda q, y=0: {"model": t+q, **({"y": y} if y else {})}
            dump(A+f"blockstates/{n}.json", {"variants": {f"shape={q}": m for q, m in (("north_south", v("")), ("east_west", v("", 90)), ("ascending_north", v("_monte")), ("ascending_south", v("_descend")), ("ascending_east", v("_monte", 90)), ("ascending_west", v("_descend", 90)), ("south_east", v("_courbe")), ("south_west", v("_courbe", 90)), ("north_west", v("_courbe", 180)), ("north_east", v("_courbe", 270)))}}); dump("src/main/resources/data/minecraft/tags/block/rails.json", {"values": [ID+n]})
        elif k in ("verriere", "draperie"): [png(q, a) for q, a in b["png"].items()]; dump(M+n+".json", {"parent": "minecraft:block/block", "textures": b["tx"], "elements": b["els"], "ambientocclusion": b.get("ao", k == "draperie"), "render_type": b.get("rendu", "minecraft:translucent" if k == "verriere" else "minecraft:solid")}); dump(A+f"blockstates/{n}.json", {"variants": turned(t)})
        elif k == "plante": dump(M+n+".json", {"parent": "minecraft:block/cross", "textures": {"cross": t}, **cut}); dump(A+f"blockstates/{n}.json", {"variants": {"": {"model": t}}}); item = {"parent": "minecraft:item/generated", "textures": {"layer0": t}}
        else:
            tx = {"t": t, "particle": t}; bs = boxes(n)
            if k == "panneau": E = [el([0, 0, 8 if b.get("milieu") else 15], [16, 16, 8 if b.get("milieu") else 15], [("north", "#t", [0, 0, 16, 16]), ("south", "#t", [16, 0, 0, 16])])] if not b.get("solid") else [box([0, 0, 14.5], [16, 16, 15.5])]
            elif k == "vitre": E = [el([0, 0, 7], [16, 16, 9], [("north", "#t", None), ("south", "#d" if b.get("dos") else "#t", None), ("east", "#w", [0, 0, 2, 16]), ("west", "#w", [0, 0, 2, 16]), ("up", "#w", [0, 0, 16, 2]), ("down", "#w", [0, 0, 16, 2])])]; tx["w"] = "minecraft:block/spruce_planks"; tx.update({"d": ID+"block/ville/"+b["dos"]} if b.get("dos") else {})
            elif k == "enseigne": tx["w"] = "minecraft:block/dark_oak_planks"; E = [el([7, 1, 2], [9, 13, 14], [("east", "#t", None), ("west", "#t", None), ("north", "#w", None), ("south", "#w", None), ("up", "#w", None), ("down", "#w", None)]), box([7.25, 14, 0], [8.75, 15.5, 16], "#w"), box([7.6, 13, 4], [8.4, 14, 5], "#w"), box([7.6, 13, 11], [8.4, 14, 12], "#w")]
            elif k == "jardiniere" and "bx" not in b: tx["w"] = "minecraft:block/spruce_planks"; E = [box([0, 0, 8], [16, 6, 16], "#w"), el([0, 6, 8.5], [16, 15, 15.5], [("north", "#t", [0, 0, 16, 16]), ("south", "#t", [0, 0, 16, 16]), ("east", "#t", [0, 0, 8, 16]), ("west", "#t", [0, 0, 8, 16]), ("up", "#t", [0, 0, 16, 8])])]
            elif k == "tonneau": tx.update(w="minecraft:block/barrel_side", d="minecraft:block/dirt"); E = [box([1, 0, 1], [15, 10, 15], "#w"), el([2, 10, 2], [14, 10.1, 14], [("up", "#d", None)])]+[el([1, 10, 4], [15, 22, 4], [("north", "#t", [0, 0, 16, 16]), ("south", "#t", [0, 0, 16, 16])]), el([1, 10, 11], [15, 22, 11], [("north", "#t", [0, 0, 16, 16]), ("south", "#t", [0, 0, 16, 16])]), el([5, 10, 1], [5, 21, 15], [("east", "#t", [0, 0, 16, 16]), ("west", "#t", [0, 0, 16, 16])]), el([12, 10, 1], [12, 21, 15], [("east", "#t", [0, 0, 16, 16]), ("west", "#t", [0, 0, 16, 16])])]
            else: E = [box(q[:3], q[3:]) for q in bs]
            dump(M+n+".json", {"parent": "minecraft:block/block", "textures": tx, "elements": E, "ambientocclusion": False, **({"render_type": "minecraft:translucent"} if b.get("translucide") else cut)}); dump(A+f"blockstates/{n}.json", {"variants": turned(t) if k in ("panneau", "vitre", "jardiniere", "enseigne") else {"": {"model": t}}})
            if k == "panneau": item = {"parent": "minecraft:item/generated", "textures": {"layer0": t}}
        if b.get("cache"): fr.pop("block.onepiecemod."+n); en.pop("block.onepiecemod."+n); out.append({q: b[q] for q in ("name", "kind", "sound", "hard", "light")} | {"solid": True, "cache": True, "boxes": boxes(n)}); continue   # un morceau de baie : pas d'objet dans l'inventaire
        dump(A+f"models/item/{n}.json", item); out.append({q: b[q] for q in ("name", "kind", "sound", "hard", "light")} | {"solid": bool(b.get("solid")), "boxes": boxes(n)} | ({"clair": True} if b.get("clair") else {}) | ({"mur": True} if b.get("mur") else {}) | ({"flammes": [[round(q/16, 3) for q in p[:3]]+[p[3]] for p in FLAMMES[n]]} if n in FLAMMES and b["kind"] != "feu" else {}) | ({"serre": True} if b.get("touffes") else {}))
        for m in names(b): tools.setdefault(b["tool"], []).append(ID+m); dump(RES+f"data/onepiecemod/loot_table/blocks/{m}.json", {"type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": ID+m}], "conditions": [{"condition": "minecraft:survives_explosion"}]+([{"condition": "minecraft:block_state_property", "block": ID+m, "properties": {"half": "lower"}}] if b["kind"] == "porte" else [])}]})
    dump(RES+"onepiece_ville.json", out)
    for t, ns in tools.items():
        p = RES+f"data/minecraft/tags/block/mineable/{t}.json"; d = json.load(open(p)) if os.path.exists(p) else {"values": []}; d["values"] += [n for n in ns if n not in d["values"]]; d["values"] = [n for n in d["values"] if not n.startswith(ID) or os.path.exists(A+f"blockstates/{n[len(ID):]}.json")];   # un nom de trop, et le jeu jette toute la liste
        json.dump(d, open(p, "w"), indent=2)
    for tag, ns in (("leaves", ["feuilles_palmier", "feuilles_pommier"]),): p = RES+f"data/minecraft/tags/block/{tag}.json"; d = json.load(open(p)); d["values"] += [ID+n for n in ns if ID+n not in d["values"]]; json.dump(d, open(p, "w"), indent=2)
    for l, d in (("fr_fr", fr), ("en_us", en)):
        p = A+f"lang/{l}.json"; s = open(p, encoding="utf-8").read().rstrip(); old = json.loads(s); new = {k: v for k, v in d.items() if k not in old}
        if new: s = s[:-1].rstrip()+",\n"+",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in new.items())+"\n}\n"; json.loads(s); open(p, "w", encoding="utf-8").write(s)
    for f_ in SUITE: f_(elements, dump)
    print(len(out), "familles", sum(len(names(b)) for b in C.values()), "blocs")
if __name__ == "__main__": main()
