"""L'aventure du dernier roi : les Berrys, le sabre du gardien, le butin des coffres anciens, les textes.
Usage : python3 tools/aventure.py   (depuis la racine du mod, apres tools/vege/ecrire.py)"""
import glob, json, os, sys
import numpy as np
from PIL import Image
RES = "src/main/resources/"; A = RES+"assets/onepiecemod/"; L = RES+"data/onepiecemod/loot_table/"; ID = "onepiecemod:"
def dump(p, o): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
# ------------------------------------------------------------------ les Berrys : une piece, un billet, une liasse (dessins a nous)
B_ = ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."]
def signe(o, x, y, c):
    """Le B barre de deux traits."""
    for j, l in enumerate(B_):
        for i, q in enumerate(l):
            if q == "#": o[y+j, x+i] = (*c, 255)
    for k in (1, 3): o[y-1, x+k] = o[y+7, x+k] = (*c, 255)
def piece():
    o = np.zeros((16, 16, 4), np.uint8); y, x = np.mgrid[0:16, 0:16]; d = np.hypot(x-7.5, y-7.5); a = np.arctan2(y-7.5, x-7.5)
    o[d < 7.3] = (120, 78, 34, 255); o[d < 6.5] = (214, 158, 72, 255); o[(d < 6.5) & (np.cos(a+2.3) > .55)] = (246, 206, 122, 255); o[(d < 6.5) & (np.cos(a-.85) > .55)] = (176, 118, 50, 255); o[d < 5.3] = (228, 178, 92, 255); signe(o, 5, 4, (128, 80, 32)); return o
def billet(fond, bord, encre, n=1):
    o = np.zeros((16, 16, 4), np.uint8)
    for k in range(n):
        x0, y0 = (0, 3) if n == 1 else (0+k, 6-2*k); o[y0:y0+(10 if n == 1 else 9), x0:x0+(16 if n == 1 else 14)] = (*bord, 255); o[y0+1:y0+(9 if n == 1 else 8), x0+1:x0+(15 if n == 1 else 13)] = (*fond, 255)
        if k == n-1:
            for q in range(2, 14 if n == 1 else 12, 2): o[y0+1, x0+q] = o[y0+(8 if n == 1 else 7), x0+q] = (*bord, 255)
            if n == 1: signe(o, x0+5, y0+1 if 0 else 4, encre); o[5:11, 2:4] = (*[int(v*.86) for v in fond], 255); o[5:11, 12:14] = (*[int(v*.86) for v in fond], 255)
            else: signe(o, x0+4, y0+1, encre); o[y0:y0+9, x0+10:x0+12] = (222, 170, 66, 255); o[y0:y0+9, x0+11] = (176, 122, 40, 255)
    return o
for n, a in (("berry_100", piece()), ("berry_1000", billet((214, 226, 190), (104, 132, 92), (62, 92, 60))), ("berry_10000", billet((236, 220, 178), (150, 108, 62), (120, 62, 40), 4))):
    Image.fromarray(a).save(A+f"textures/item/{n}.png"); dump(A+f"models/item/{n}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": ID+"item/"+n}})
# ------------------------------------------------------------------ le sabre : le meme maillage que dans les mains du gardien
img = json.load(open(A+"maillages/gardien.json")); im = next(q["images"] for q in img["os"] if q["nom"] == "sabre")
P3 = {"rotation": [-22, 180, 0], "translation": [0, 5.8, -.75], "scale": [.95, .95, .95]}; P1 = {"rotation": [-38, 212, -12], "translation": [1.5, 4.4, -1.5], "scale": [.68, .68, .68]}   # la lame pointe devant, le fil en bas et vers l'avant
dump(A+"models/item/trident_gardien.json", {"loader": "neoforge:separate_transforms", "parent": "neoforge:item/default", "gui_light": "front", "base": {"parent": ID+"item/trident_gardien_main"}, "perspectives": {"gui": {"parent": "minecraft:item/generated", "textures": {"layer0": ID+"item/trident_gardien"}}}})
dump(A+"models/item/trident_gardien_main.json", {"loader": ID+"maille", "maille": "trident_gardien", "render_type": "minecraft:cutout", "textures": {**{f"t{k}": ID+"block/nature/"+t for k, t in enumerate(im)}, "particle": ID+"block/nature/sc_or"}, "display": {
    "thirdperson_righthand": P3, "thirdperson_lefthand": P3, "firstperson_righthand": P1, "firstperson_lefthand": P1, "gui": {"rotation": [0, 0, -45], "translation": [-2.1, -2.1, 0], "scale": [.52, .52, .52]}, "ground": {"translation": [0, 4, 0], "scale": [.5, .5, .5]}, "fixed": {"rotation": [0, 180, -45], "scale": [.6, .6, .6]}}})
dump(A+"models/item/gardien_roi_spawn_egg.json", {"parent": "minecraft:item/template_spawn_egg"})
# ------------------------------------------------------------------ l'orbe de la Sibylle : le monde fendu qu'elle tient entre ses mains
om = json.load(open(A+"maillages/sibylle.json")); oi = next(q["images"] for q in om["os"] if q["nom"] == "orbe"); fi = next(q["images"] for q in om["os"] if q["nom"] == "fentes"); oi = om.get("orbe_item", oi)
dump(A+"models/item/orbe_sibylle.json", {"loader": "neoforge:separate_transforms", "parent": "neoforge:item/default", "gui_light": "front", "base": {"parent": ID+"item/orbe_sibylle_main"}, "perspectives": {"gui": {"parent": "minecraft:item/generated", "textures": {"layer0": ID+"item/orbe_sibylle"}}}})
O3 = {"rotation": [0, 20, 0], "translation": [0, 3.2, 1.2], "scale": [.52, .52, .52]}; O1 = {"rotation": [0, 30, 0], "translation": [.6, 3.6, 0], "scale": [.34, .34, .34]}
dump(A+"models/item/orbe_sibylle_main.json", {"loader": ID+"maille", "maille": "orbe_sibylle", "render_type": "minecraft:cutout", "textures": {**{f"t{k}": ID+"block/nature/"+t for k, t in enumerate(oi)}, "particle": ID+"block/nature/"+oi[0]}, "display": {
    "thirdperson_righthand": O3, "thirdperson_lefthand": O3, "firstperson_righthand": O1, "firstperson_lefthand": O1, "gui": {"scale": [.8, .8, .8]}, "ground": {"translation": [0, 3, 0], "scale": [.5, .5, .5]}, "fixed": {"scale": [.8, .8, .8]}}})
dump(A+"models/item/sibylle_spawn_egg.json", {"parent": "minecraft:item/template_spawn_egg"})
# ------------------------------------------------------------------ le poing du colosse : son avant-bras et sa main, enfiles sur le bras
gi = json.load(open(A+"maillages/titan.json"))["gantelet"]
dump(A+"models/item/gantelet_colosse.json", {"loader": "neoforge:separate_transforms", "parent": "neoforge:item/default", "gui_light": "front", "base": {"parent": ID+"item/gantelet_colosse_main"}, "perspectives": {"gui": {"parent": "minecraft:item/generated", "textures": {"layer0": ID+"item/gantelet_colosse"}}}})
G3 = {"rotation": [90, 0, 0], "translation": [0, .4, 4.6], "scale": [.86, .92, .86]}; G1 = {"rotation": [120, -90, -18], "translation": [-.6, 1.2, -5.6], "scale": [.76, .76, .76]}
dump(A+"models/item/gantelet_colosse_main.json", {"loader": ID+"maille", "maille": "gantelet_colosse", "render_type": "minecraft:cutout", "textures": {**{f"t{k}": ID+"block/nature/"+t for k, t in enumerate(gi)}, "particle": ID+"block/nature/"+gi[0]}, "display": {
    "thirdperson_righthand": G3, "thirdperson_lefthand": G3, "firstperson_righthand": G1, "firstperson_lefthand": G1, "gui": {"rotation": [14, 28, 0], "scale": [.8, .8, .8]}, "ground": {"rotation": [90, 0, 0], "translation": [0, 4, 0], "scale": [.6, .6, .6]}, "fixed": {"rotation": [0, 180, 0], "scale": [.8, .8, .8]}}})
dump(A+"models/item/colosse_dieu_spawn_egg.json", {"parent": "minecraft:item/template_spawn_egg"})
# ------------------------------------------------------------------ la lame du pegase : une de ses plumes, montee en sabre
li = json.load(open(A+"maillages/lame_pegase.json"))["images"]
dump(A+"models/item/lame_pegase.json", {"loader": "neoforge:separate_transforms", "parent": "neoforge:item/default", "gui_light": "front", "base": {"parent": ID+"item/lame_pegase_main"}, "perspectives": {"gui": {"parent": "minecraft:item/generated", "textures": {"layer0": ID+"item/lame_pegase"}}}})
L3 = {"rotation": [-22, 90, 0], "translation": [0, 5.8, -.75], "scale": [.95, .95, .95]}; L1 = {"rotation": [-38, 200, -12], "translation": [1.5, 4.4, -1.5], "scale": [.68, .68, .68]}
dump(A+"models/item/lame_pegase_main.json", {"loader": ID+"maille", "maille": "lame_pegase", "render_type": "minecraft:cutout", "textures": {**{f"t{k}": ID+"block/nature/"+t for k, t in enumerate(li)}, "particle": ID+"block/nature/"+li[0]}, "display": {
    "thirdperson_righthand": L3, "thirdperson_lefthand": L3, "firstperson_righthand": L1, "firstperson_lefthand": L1, "gui": {"rotation": [0, 0, -45], "translation": [-2.1, -2.1, 0], "scale": [.52, .52, .52]}, "ground": {"translation": [0, 4, 0], "scale": [.5, .5, .5]}, "fixed": {"rotation": [0, 180, -45], "scale": [.6, .6, .6]}}})
dump(A+"models/item/homme_pegase_spawn_egg.json", {"parent": "minecraft:item/template_spawn_egg"})
# ------------------------------------------------------------------ le boulet du geolier : une poignee, quatre maillons, la boule a pointes ; et la clef des cachots
def pave_(a, b, t, n=6): return {"from": [round(v, 2) for v in a], "to": [round(v, 2) for v in b], "faces": {f: {"texture": "#"+t, "uv": [round(v, 2) for v in ((a[0]*3) % 5, (a[1]*3) % 5, (a[0]*3) % 5+min(11, max(.6, (b[0]-a[0] if f not in ("east", "west") else b[2]-a[2])*1.5)), (a[1]*3) % 5+min(11, max(.6, (b[1]-a[1] if f not in ("up", "down") else b[2]-a[2])*1.5)))]} for f in ("north", "south", "east", "west", "up", "down")}}
E_ = [pave_((7, 14, 7), (9, 22, 9), "cuir"), pave_((6.6, 21.6, 6.6), (9.4, 23, 9.4), "or"), pave_((6.6, 13, 6.6), (9.4, 14.4, 9.4), "or")]
for i, y in enumerate((10.2, 7.8, 5.4, 3.0)):
    x0, z0 = (1.5, .35) if i % 2 else (.35, 1.5); E_ += [pave_((8-x0-.3, y, 8-z0-.3), (8-x0+.4 if x0 > 1 else 8+x0+.3, y+3.2, 8+z0+.3 if x0 > 1 else 8-z0+.4), "clair"), pave_((8+x0-.4 if x0 > 1 else 8-x0-.3, y, 8-z0-.3 if x0 > 1 else 8+z0-.4), (8+x0+.3, y+3.2, 8+z0+.3), "clair"), pave_((8-x0-.28, y, 8-z0-.28), (8+x0+.28, y+.8, 8+z0+.28), "clair"), pave_((8-x0-.28, y+2.4, 8-z0-.28), (8+x0+.28, y+3.2, 8+z0+.28), "clair")]
c_, h_ = (8, -4.2, 8), 4.6; E_ += [pave_([v-h_ for v in c_], [v+h_ for v in c_], "fer")]
for ax in range(3):
    for s in (-1, 1):
        for u, w in ((0, 2.5), (2.5, 0), (0, -2.5), (-2.5, 0)) if ax != 1 or s < 0 else ((2.7, 2.7), (-2.7, 2.7), (2.7, -2.7), (-2.7, -2.7)):
            for e_, r_ in ((.8, 1.05), (1.5, .62), (2.1, .26)):
                a, b = list(c_), list(c_); k1, k2 = (ax+1) % 3, (ax+2) % 3; a[k1] += u-r_; b[k1] += u+r_; a[k2] += w-r_; b[k2] += w+r_; lo, hi = (c_[ax]+h_-.1, c_[ax]+h_+e_) if s > 0 else (c_[ax]-h_-e_, c_[ax]-h_+.1); a[ax], b[ax] = lo, hi; E_.append(pave_(a, b, "clair"))
B3 = {"rotation": [90, 0, 0], "translation": [0, 1.4, 5.6], "scale": [.72, .72, .72]}; B1 = {"rotation": [8, 20, 152], "translation": [1.2, 6.4, 0], "scale": [.5, .5, .5]}
BG_ = {"gui_light": "side", "textures": {"fer": ID+"block/ville/fer_geolier", "clair": ID+"block/ville/fer_clef", "cuir": ID+"block/ville/cuir_mat", "or": ID+"block/ville/or_sombre", "particle": ID+"block/ville/fer_geolier"}, "elements": E_, "display": {
    "thirdperson_righthand": B3, "thirdperson_lefthand": B3, "firstperson_righthand": B1, "firstperson_lefthand": B1, "gui": {"rotation": [28, 35, -42], "translation": [-.6, 0, 0], "scale": [.44, .44, .44]}, "ground": {"translation": [0, 5, 0], "scale": [.5, .5, .5]}, "fixed": {"rotation": [0, 180, -42], "scale": [.5, .5, .5]}, "head": {"translation": [0, 12, 0]}}}; dump(A+"models/item/boulet_geolier.json", {**BG_, "overrides": [{"predicate": {ID+"parti": 1}, "model": ID+"item/boulet_geolier_parti"}]}); dump(A+"models/item/boulet_geolier_parti.json", {**BG_, "elements": E_[:7]})   # quand le boulet vole, il ne reste que la poignee
# ------------------------------------------------------------------ la pioche du colosse de la mine : les memes pieces que la sienne (tools/vege/minier.py), en petit ; l'or est celui de la mine (or_poli)
def piece_(c, d, t, an=0, rang=1, col=0):   # une brique : son milieu, sa taille, sa matiere, son angle (multiples de 22.5)
    a, b = [round(c[i]-d[i]/2, 3) for i in range(3)], [round(c[i]+d[i]/2, 3) for i in range(3)]; F = {}
    for f in ("north", "south", "east", "west", "up", "down"):
        w, h = (d[0] if f not in ("east", "west") else d[2]), (d[1] if f not in ("up", "down") else d[2])
        if t == "or": r_ = {"up": max(0, rang-1), "down": min(3, rang+1)}.get(f, rang); x, y = 4*((col+(f in ("north", "east"))) % 4), 4*r_; F[f] = {"texture": "#or", "uv": [x+.1, y+.1, x+3.9, y+3.9]}
        else: x, y = (c[0]*3+col*5) % 6, (c[1]*2.3) % 6; F[f] = {"texture": "#"+t, "uv": [round(v, 2) for v in (x, y, min(16, x+max(1, w*2.2)), min(16, y+max(1, h*2.2)))]}
    return {"from": a, "to": b, **({"rotation": {"origin": [round(v, 3) for v in c], "axis": "z", "angle": an}} if an else {}), "faces": F}
U_ = .235; q_ = lambda x, y, z=0.: (8+x*U_, 8+(y-50)*U_, 8+z*U_); s_ = lambda *d: [round(v*U_, 3) for v in d]
PM_ = [piece_(q_(0, 46), s_(6.2, 74, 6.2), "sombre"), piece_(q_(0, 5), s_(10.8, 10, 10.8), "roche"), piece_(q_(0, 5), s_(8.6, 12, 8.6), "sombre", col=1), *[piece_(q_(0, y), s_(9, 4.8, 9), "or", rang=1, col=i) for i, y in enumerate((22, 40, 62, 74.6))],
    piece_(q_(0, 84.2), s_(11.4, 12.8, 10), "roche"), piece_(q_(-8, 84.6), s_(6.4, 9.8, 8), "sombre"), piece_(q_(8.2, 84.2), s_(6.6, 10.4, 8), "sombre", col=2), piece_(q_(12.6, 84.6), s_(6, 6.6, 7), "roche", -22.5), piece_(q_(.2, 91.8), s_(8.2, 3.6, 8.6), "or", rang=0, col=1), piece_(q_(1.4, 93.2), s_(6.2, 3.2, 6.2), "or", rang=0, col=2), piece_(q_(-12.6, 83.8), s_(5.6, 6.8, 6.8), "or", 22.5, 1, 3), piece_(q_(-16.4, 81.2), s_(5, 6.4, 5.8), "or", 22.5, 1, 0),
    piece_(q_(9.2, 80.4), s_(7.4, 8.4, 6.2), "or", 0, 1, 1), piece_(q_(14.4, 78), s_(8, 7.8, 6), "or", -45, 1, 2), piece_(q_(18, 73), s_(6.8, 7.4, 5.6), "or", 22.5, 1, 3), piece_(q_(19.9, 67.6), s_(4.6, 7, 4.8), "or", 22.5, 2, 0), piece_(q_(20.7, 62.6), s_(2.6, 6, 3.4), "or", 0, 2, 1), piece_(q_(20.9, 58.6), s_(1.3, 4, 2), "or", 0, 2, 2)]
import numpy as np_; RC_ = np_.random.default_rng(12)
for n_, c_r in (("roche", (126, 98, 102)), ("sombre", (88, 66, 72))):
    g_ = np_.ones((16, 16))+.05*(RC_.random((16, 16))-.5)*2
    for _ in range(16): x_, y_, l_, h_r = RC_.integers(0, 14), RC_.integers(0, 14), RC_.integers(2, 6), RC_.integers(2, 5); g_[y_:y_+h_r, x_:x_+l_] += RC_.uniform(-.08, .09)
    Im_2 = __import__("PIL.Image", fromlist=["Image"]); Im_2.fromarray(np_.clip(np_.array(c_r)*g_[..., None], 0, 255).astype(np_.uint8)).save(A+f"textures/item/pioche_colosse_{n_}.png", optimize=True)
dump(A+"models/item/pioche_colosse.json", {"gui_light": "side", "textures": {"roche": ID+"item/pioche_colosse_roche", "sombre": ID+"item/pioche_colosse_sombre", "or": ID+"block/ville/or_poli", "particle": ID+"item/pioche_colosse_roche"}, "elements": PM_, "display": {
    "thirdperson_righthand": {"rotation": [0, -90, 10], "translation": [0, 5, .5], "scale": [1.05, 1.05, 1.05]}, "thirdperson_lefthand": {"rotation": [0, 90, -10], "translation": [0, 5, .5], "scale": [1.05, 1.05, 1.05]}, "firstperson_righthand": {"rotation": [0, -90, -18], "translation": [1.1, 3.6, .6], "scale": [.76, .76, .76]}, "firstperson_lefthand": {"rotation": [0, 90, 18], "translation": [1.1, 3.6, .6], "scale": [.76, .76, .76]},
    "gui": {"rotation": [14, 24, -40], "translation": [-.6, -.6, 0], "scale": [.66, .66, .66]}, "ground": {"translation": [0, 4, 0], "scale": [.6, .6, .6]}, "fixed": {"rotation": [0, 180, -45], "scale": [.72, .72, .72]}, "head": {"translation": [0, 12, 0]}}}); dump(A+"models/item/colosse_mine_spawn_egg.json", {"parent": "minecraft:item/template_spawn_egg"})
from PIL import Image as Im_; K_ = Im_.new("RGBA", (16, 16)); TR_ = dict(a=(190, 158, 142), b=(142, 110, 98), c=(94, 70, 64), o=(244, 182, 62), p=(184, 118, 32), s=(40, 28, 28))
for y, l in enumerate(("................", "..........sss...", ".........saabs..", "........saasabs.", "........sasssbs.", ".......ssbs.sbs.", "......sabsbabcs.", ".....sabcsbbcs..", "....sabcssccs...", "...sabcs.sss....", ".sssbcs.........", "soopcs..........", ".sopops.........", "..sopops........", "...sssps........", "......ss........")): [K_.putpixel((x, y), (*TR_[q], 255)) for x, q in enumerate(l) if q != "."]
K_.save(A+"textures/item/clef_cachot.png"); dump(A+"models/item/clef_cachot.json", {"parent": "minecraft:item/generated", "textures": {"layer0": ID+"item/clef_cachot"}}); dump(A+"models/item/geolier_spawn_egg.json", {"parent": "minecraft:item/template_spawn_egg"})
# ------------------------------------------------------------------ le butin
def e(nom, poids, a=1, b=None): return {"type": "minecraft:item", "name": nom if ":" in nom else ID+nom, "weight": poids, **({"functions": [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": a, "max": b or a}}]} if (b or a) > 1 else {})}
def tire(a, b, *l): return {"rolls": {"type": "minecraft:uniform", "min": a, "max": b} if b != a else a, "entries": list(l)}
def rare(chance, *l): return {**tire(1, 1, *l), "conditions": [{"condition": "minecraft:random_chance", "chance": chance}]}
M = "minecraft:"; FRUITS = sorted(set(__import__("re").findall(r'ITEMS\.register\("(\w+_fruit)"', open("src/main/java/net/lecailloue/onepiece/OnePieceMod.java", encoding="utf-8").read()))); fruits = [e(f, 1) for f in FRUITS]
livre = {"type": M+"item", "name": M+"book", "weight": 6, "functions": [{"function": M+"enchant_randomly"}]}
butin = {
    "tombe": [tire(1, 2, e("berry_100", 5, 3, 9), e("berry_1000", 2, 1, 2)), tire(3, 6, e(M+"bone", 8, 1, 4), e(M+"gold_nugget", 8, 3, 12), e(M+"gold_ingot", 5, 1, 3), e(M+"lapis_lazuli", 5, 2, 7), e(M+"amethyst_shard", 6, 2, 6), e(M+"arrow", 5, 3, 9), e(M+"copper_ingot", 5, 2, 6), livre), rare(.35, e(M+"diamond", 3, 1, 2), e(M+"emerald", 4, 1, 3), e(M+"golden_apple", 2))],
    "ruine": [tire(1, 3, e("berry_100", 5, 4, 12), e("berry_1000", 3, 1, 3)), tire(4, 7, e(M+"gold_ingot", 6, 2, 5), e(M+"iron_ingot", 6, 2, 6), e(M+"emerald", 5, 1, 4), e(M+"amethyst_shard", 5, 2, 6), e(M+"golden_carrot", 5, 2, 5), e(M+"honeycomb", 3, 2, 5), e(M+"spyglass", 1), e(M+"name_tag", 2), livre), rare(.6, e(M+"diamond", 5, 1, 3), e(M+"golden_apple", 4, 1, 2), e(M+"ender_pearl", 3, 1, 3)), rare(.06, *fruits)],
    "abysses": [tire(2, 3, e("berry_1000", 5, 2, 5), e("berry_10000", 1)), tire(5, 9, e(M+"prismarine_crystals", 8, 4, 12), e(M+"prismarine_shard", 8, 4, 12), e(M+"nautilus_shell", 5, 1, 3), e(M+"gold_ingot", 7, 3, 8), e(M+"diamond", 5, 1, 4), e(M+"emerald", 5, 2, 6), e(M+"lapis_lazuli", 5, 4, 10), e(M+"turtle_scute", 2, 1, 2), livre), rare(.4, e(M+"trident", 2), e(M+"heart_of_the_sea", 3), e(M+"golden_apple", 5, 1, 3)), rare(.12, *fruits)],
    "roi": [tire(1, 1, *fruits), tire(1, 1, e("berry_10000", 1, 4, 8)), tire(2, 3, e("berry_1000", 1, 4, 10)), tire(7, 10, e(M+"gold_block", 7, 1, 4), e(M+"diamond", 8, 2, 6), e(M+"emerald", 8, 4, 10), e(M+"amethyst_shard", 6, 6, 14), e(M+"golden_apple", 5, 1, 3), e(M+"netherite_scrap", 2, 1, 2), livre), rare(.5, e(M+"enchanted_golden_apple", 2), e(M+"totem_of_undying", 2), e(M+"netherite_ingot", 1))]}
armes = lambda *l: [{"type": M+"item", "name": M+q, "weight": w, "functions": [{"function": M+"enchant_with_levels", "levels": {"type": M+"uniform", "min": 8, "max": 24}}, {"function": M+"set_damage", "damage": {"type": M+"uniform", "min": .35, "max": .95}}]} for q, w in l]
dump(L+"chests/chateau.json", {"type": M+"chest", "pools": [tire(1, 2, e("berry_100", 6, 4, 14), e("berry_1000", 4, 1, 3)), tire(4, 7, e(M+"gold_ingot", 7, 1, 5), e(M+"iron_ingot", 8, 2, 7), e(M+"gold_nugget", 6, 4, 14), e(M+"emerald", 5, 1, 4), e(M+"arrow", 6, 6, 20), e(M+"bread", 5, 2, 6), e(M+"bone", 5, 2, 6), e(M+"candle", 3, 1, 4), e(M+"book", 4, 1, 4), e(M+"red_wool", 3, 1, 5), e(M+"name_tag", 2), e(M+"saddle", 2), livre), rare(.55, *armes(("iron_sword", 5), ("iron_helmet", 4), ("iron_chestplate", 4), ("chainmail_chestplate", 4), ("crossbow", 4), ("bow", 3), ("shield", 0) if 0 else ("iron_axe", 3), ("diamond_sword", 1))), rare(.35, e(M+"diamond", 4, 1, 3), e(M+"golden_apple", 4, 1, 2), e(M+"experience_bottle", 4, 2, 6)), rare(.05, *fruits)]})
dump(L+"chests/chateau_roi.json", {"type": M+"chest", "pools": [tire(1, 1, e("berry_10000", 1, 2, 5)), tire(1, 2, e("berry_1000", 1, 4, 10)), tire(5, 8, e(M+"gold_block", 6, 1, 3), e(M+"gold_ingot", 8, 6, 16), e(M+"diamond", 7, 2, 5), e(M+"emerald", 7, 4, 10), e(M+"golden_apple", 5, 1, 3), e(M+"experience_bottle", 5, 4, 12), e(M+"golden_carrot", 3, 4, 10), livre), rare(.7, *armes(("diamond_sword", 4), ("golden_helmet", 4), ("diamond_chestplate", 2), ("diamond_axe", 2))), rare(.30, *fruits), rare(.25, e(M+"enchanted_golden_apple", 2), e(M+"netherite_scrap", 4, 1, 2), e(M+"totem_of_undying", 1))]})
for n, p in butin.items(): dump(L+f"chests/ely_{n}.json", {"type": M+"chest", "pools": p})
dump(L+"entities/gardien_roi.json", {"type": M+"entity", "pools": [tire(1, 1, e("trident_gardien", 1)), tire(1, 1, e("berry_10000", 1, 2, 4)), tire(1, 1, e(M+"amethyst_shard", 1, 6, 14))]})
dump(L+"entities/sibylle.json", {"type": M+"entity", "pools": [tire(1, 1, e("orbe_sibylle", 1)), tire(1, 1, e("berry_10000", 1, 3, 6)), tire(1, 1, e(M+"prismarine_crystals", 1, 8, 16)), tire(1, 1, e(M+"heart_of_the_sea", 1)), rare(.5, *fruits)]})
dump(L+"entities/colosse_dieu.json", {"type": M+"entity", "pools": [tire(1, 1, e("gantelet_colosse", 1)), tire(1, 1, e("berry_10000", 1, 4, 8)), tire(1, 1, e(M+"gold_block", 1, 3, 7)), tire(1, 1, e(M+"emerald", 1, 4, 10)), rare(.5, *fruits)]})
dump(L+"entities/homme_pegase.json", {"type": M+"entity", "pools": [tire(1, 1, e("lame_pegase", 1)), tire(1, 1, e("berry_10000", 1, 4, 8)), tire(1, 1, e(M+"feather", 1, 8, 16)), tire(1, 1, e(M+"diamond", 1, 3, 7)), tire(1, 1, e(M+"emerald", 1, 6, 12)), rare(.5, *fruits)]})
dump(L+"entities/geolier.json", {"type": M+"entity", "pools": [tire(1, 1, e("boulet_geolier", 1)), tire(1, 1, e("berry_10000", 1, 4, 8)), tire(1, 1, e(M+"iron_block", 1, 4, 8)), tire(1, 1, e(M+"gold_ingot", 1, 8, 18)), tire(1, 1, e(M+"diamond", 1, 3, 7)), rare(.5, *fruits)]})
dump(L+"entities/colosse_mine.json", {"type": M+"entity", "pools": [tire(1, 1, e("pioche_colosse", 1)), tire(1, 1, e("berry_10000", 1, 4, 8)), tire(1, 1, e(M+"raw_gold", 1, 16, 32)), tire(1, 1, e(M+"gold_block", 1, 3, 7)), tire(1, 1, e(M+"diamond", 1, 3, 7)), rare(.5, *fruits)]})
for n in ("coffre_antique",): dump(L+f"blocks/{n}.json", {"type": M+"block", "pools": [{"rolls": 1, "entries": [{"type": M+"item", "name": ID+n}], "conditions": [{"condition": M+"survives_explosion"}]}]})
# ------------------------------------------------------------------ les textes
T = {
    "entity.onepiecemod.colosse_mine": ("Colosse de la mine d'or", "Colossus of the Gold Mine"), "item.onepiecemod.colosse_mine_spawn_egg": ("Œuf : colosse de la mine d'or", "Colossus of the Gold Mine Spawn Egg"), "entity.onepiecemod.eclat_mine": ("Éclat de la mine", "Mine Shard"),
    "item.onepiecemod.pioche_colosse": ("Pioche du colosse", "Colossus Pickaxe"), "onepiecemod.pioche_colosse.tooltip": ("Creuse trois blocs sur trois (accroupi : un seul)", "Digs three by three blocks (sneaking: just one)"), "onepiecemod.pioche_colosse.tooltip2": ("Clic droit : des cristaux d'or jaillissent droit devant", "Right-click: gold crystals burst out straight ahead"),
    "entity.onepiecemod.geolier": ("Geôlier des cachots oubliés", "Jailer of the Forgotten Dungeon"), "item.onepiecemod.geolier_spawn_egg": ("Œuf : geôlier des cachots oubliés", "Jailer of the Forgotten Dungeon Spawn Egg"), "entity.onepiecemod.boulet_vole": ("Boulet du geôlier", "Jailer's Ball and Chain"),
    "item.onepiecemod.boulet_geolier": ("Boulet du geôlier", "Jailer's Ball and Chain"), "onepiecemod.boulet_geolier.tooltip": ("Clic droit : le boulet part et ramène ce qu'il accroche", "Right-click: hurl the ball, it drags back what it hooks"),
    "onepiecemod.boulet_geolier.tooltip2": ("Accroupi + clic droit : il fauche tout autour", "Sneak + right-click: it mows down everything around"), "item.onepiecemod.clef_cachot": ("Clef des cachots", "Dungeon Key"),
    "onepiecemod.geolier.prise": ("Une clef des cachots ! Il en faut trois pour la grande serrure, au fond de l'arène.", "A dungeon key! The great lock, deep in the arena, takes three."), "onepiecemod.geolier.vide": ("Un clou vide. Quelqu'un finira bien par y remettre une clef…", "An empty nail. Someone will hang a key there again…"),
    "onepiecemod.geolier.attend": ("La grande serrure du geôlier : %s clef(s) sur 3. Les autres pendent dans la prison : un cachot du couloir, la galerie du milieu, le fond du puits.", "The jailer's great lock: %s of 3 keys. The others hang in the prison: a cell off the corridor, the middle gallery, the bottom of the shaft."),
    "onepiecemod.geolier.tourne": ("La serrure grince, une cloche sonne au loin… %s sur 3", "The lock grinds, a bell tolls far away… %s of 3"), "onepiecemod.geolier.deja": ("Trop tard : il arrive !", "Too late: he is coming!"),
    "onepiecemod.geolier.dort": ("La serrure est grippée. Il faudra revenir demain.", "The lock is jammed. Come back tomorrow."), "onepiecemod.geolier.paisible": ("La clef ne tourne pas : le monde est en paisible.", "The key will not turn: the world is set to Peaceful."), "onepiecemod.geolier.muette": ("Cette serrure n'ouvre rien ici.", "This lock opens nothing here."),
    "onepiecemod.geolier.ouvre": ("La cloche sonne", "The Bell Tolls"), "onepiecemod.geolier.ouvre.sub": ("La herse tombe. Quelque chose marche au-dessus…", "The portcullis falls. Something walks overhead…"),
    "onepiecemod.geolier.vient": ("Le Geôlier", "The Jailer"), "onepiecemod.geolier.vient.sub": ("Personne ne sort d'ici", "No one leaves this place"), "onepiecemod.geolier.rougit": ("Le fer rougit", "The Iron Glows Red"), "onepiecemod.geolier.rougit.sub": ("Son boulet brûle tout ce qu'il touche", "His ball burns all it touches"),
    "onepiecemod.geolier.vaincu": ("Le geôlier est tombé", "The Jailer Falls"), "onepiecemod.geolier.vaincu.sub": ("Son boulet est à toi, les cachots sont libres", "His ball is yours, the cells are free"), "onepiecemod.geolier.commande": ("C'est fait.", "Done."),
    "item.onepiecemod.berry_100": ("Pièce de 100 Berrys", "100 Berry Coin"), "item.onepiecemod.berry_1000": ("Billet de 1 000 Berrys", "1,000 Berry Note"), "item.onepiecemod.berry_10000": ("Liasse de 10 000 Berrys", "10,000 Berry Bundle"),
    "item.onepiecemod.trident_gardien": ("Sabre du gardien", "Guardian's Sabre"), "onepiecemod.trident_gardien.tooltip": ("Clic droit : frappe le sol, l'onde repousse tout autour", "Right-click: strike the ground, the shockwave hurls foes away"),
    "entity.onepiecemod.gardien_roi": ("Gardien du dernier roi", "Guardian of the Last King"), "item.onepiecemod.gardien_roi_spawn_egg": ("Œuf : gardien du dernier roi", "Guardian of the Last King Spawn Egg"),
    "onepiecemod.gardien.eveil": ("La pierre craque… le gardien du roi se réveille !", "The stone cracks… the king's guardian awakens!"),
    "onepiecemod.feux.attend": ("Un feu sacré, éteint depuis des siècles. Il attend une flamme : briquet, torche ou flèche enflammée.", "A sacred fire, dead for centuries. It awaits a flame: flint and steel, torch or flaming arrow."),
    "onepiecemod.feux.porte": ("La porte du roi est scellée. Feux sacrés rallumés : %s sur %s", "The king's door is sealed. Sacred fires rekindled: %s of %s"),
    "onepiecemod.feux.titre": ("Feu sacré : %s sur %s", "Sacred Fire: %s of %s"), "onepiecemod.feux.encore": ("La cité se souvient…", "The city remembers…"), "onepiecemod.feux.tous": ("La flamme court dans toute la cité !", "The flame races through the whole city!"),
    "onepiecemod.feux.ouverte": ("La porte s'ouvre", "The Door Opens"), "onepiecemod.feux.ouverte.sub": ("La chambre du roi t'attend, au bout de la nécropole", "The king's chamber awaits beyond the necropolis"),
    "onepiecemod.feux.coffre": ("Le coffre est scellé : son gardien veille encore !", "The chest is sealed: its guardian still stands!"), "onepiecemod.feux.vaincu": ("Le gardien est tombé", "The Guardian Falls"), "onepiecemod.feux.vaincu.sub": ("Le trésor du dernier roi est à toi", "The last king's treasure is yours"),
    "onepiecemod.feux.recommence": ("L'aventure du roi recommence : feux éteints, porte fermée, gardien à son poste.", "The king's quest is reset: fires out, door shut, guardian at his post."), "onepiecemod.feux.commande": ("Les feux sacrés sont rallumés.", "The sacred fires are rekindled."),
    "title.onepiecemod.ely_cite_eteinte.sub": ("Sept feux sacrés y dorment encore", "Seven sacred fires still sleep here"),
    "title.onepiecemod.ely_sanctuaire": ("Sanctuaire des Abysses", "Sanctuary of the Deep"), "title.onepiecemod.ely_sanctuaire.sub": ("Là où la mer a gardé le silence", "Where the sea has kept its silence"),
    "title.onepiecemod.ely_epave": ("L'Épave aux Coraux", "The Coral Wreck"), "title.onepiecemod.ely_epave.sub": ("Son équipage n'est jamais rentré", "Its crew never came home"),
    "title.onepiecemod.ely_crypte": ("Crypte de la Sibylle", "Crypt of the Sibyl"), "title.onepiecemod.ely_crypte.sub": ("Elle savait que la mer viendrait", "She knew the sea would come"),
    "entity.onepiecemod.sibylle": ("Sibylle engloutie", "Drowned Sibyl"), "item.onepiecemod.sibylle_spawn_egg": ("Œuf : Sibylle engloutie", "Drowned Sibyl Spawn Egg"),
    "item.onepiecemod.orbe_sibylle": ("Orbe de la Sibylle", "Orb of the Sibyl"), "onepiecemod.orbe_sibylle.tooltip": ("Clic droit : une vague repousse tout, et l'eau te laisse respirer, nager vite et voir", "Right-click: a wave hurls foes away, and the sea lets you breathe, swim fast and see"),
    "onepiecemod.sibylle.perle": ("Perle %s sur %s", "Pearl %s of %s"), "onepiecemod.sibylle.encore": ("Sa lumière file vers le dauphin de pierre…", "Its light drifts to the stone dolphin…"),
    "onepiecemod.sibylle.dauphin": ("Le dauphin de pierre frémit", "The stone dolphin stirs"), "onepiecemod.sibylle.trepied": ("Le trépied de la crypte attend une main", "The crypt's tripod awaits a hand"),
    "onepiecemod.sibylle.morte": ("La perle a donné sa lumière.", "The pearl has given its light."), "onepiecemod.sibylle.ouvert": ("Le passage s'ouvre", "The Passage Opens"), "onepiecemod.sibylle.ouvert.sub": ("Derrière le dauphin, un escalier descend", "Behind the dolphin, stairs lead down"),
    "onepiecemod.sibylle.nom": ("Sibylle engloutie", "Drowned Sibyl"), "onepiecemod.sibylle.eveil": ("« J'avais vu ta venue. »", "“I foresaw your coming.”"),
    "onepiecemod.sibylle.manque": ("Le trépied est froid. Perles offertes : %s sur %s", "The tripod is cold. Pearls offered: %s of %s"), "onepiecemod.sibylle.repos": ("La Sibylle dort. Les perles se rallumeront dans un jour.", "The Sibyl sleeps. The pearls will rekindle within a day."),
    "onepiecemod.sibylle.paisible": ("Rien ne répond : le monde est en paisible.", "Nothing answers: the world is set to Peaceful."),
    "onepiecemod.sibylle.vaincue": ("La Sibylle se tait", "The Sibyl Falls Silent"), "onepiecemod.sibylle.vaincue.sub": ("L'eau l'a reprise, son orbe est à toi", "The sea has taken her, her orb is yours"), "onepiecemod.sibylle.commande": ("C'est fait.", "Done."),
    "entity.onepiecemod.colosse_dieu": ("Colosse du dieu endormi", "Colossus of the Sleeping God"), "item.onepiecemod.colosse_dieu_spawn_egg": ("Œuf : colosse du dieu endormi", "Colossus of the Sleeping God Spawn Egg"),
    "item.onepiecemod.gantelet_colosse": ("Poing du colosse", "Fist of the Colossus"), "onepiecemod.gantelet_colosse.tooltip": ("Clic droit : frappe le sol, une faille court droit devant et fait tout sauter", "Right-click: strike the ground, a rift races ahead and hurls everything up"),
    "onepiecemod.offrande.attend": ("Sa paume est vide. De l'or jeté dans l'eau, sous son visage, lui rappellerait les prières…", "His palm is empty. Gold thrown in the water beneath his face would remind him of prayers…"),
    "onepiecemod.offrande.refus": ("Le dieu n'en veut pas. Il attend de l'or, ou des Berrys.", "The god does not want this. He awaits gold, or Berries."), "onepiecemod.offrande.dort": ("Le dieu dort. Il faudra revenir demain.", "The god sleeps. Come back tomorrow."),
    "onepiecemod.offrande.deja": ("Son colosse est déjà debout !", "His colossus already stands!"), "onepiecemod.offrande.paisible": ("Rien ne répond : le monde est en paisible.", "Nothing answers: the world is set to Peaceful."),
    "onepiecemod.offrande.accepte": ("L'offrande est prise", "The Offering Is Taken"), "onepiecemod.offrande.accepte.sub": ("Le dieu entrouvre les yeux…", "The god half-opens his eyes…"),
    "onepiecemod.offrande.vient": ("Le colosse se lève", "The Colossus Rises"), "onepiecemod.offrande.vient.sub": ("Montre que tu mérites d'être exaucé", "Prove your prayer is worthy"),
    "onepiecemod.offrande.vaincu": ("Le colosse est tombé", "The Colossus Falls"), "onepiecemod.offrande.vaincu.sub": ("Le dieu referme les yeux, il t'a exaucé", "The god closes his eyes, your prayer is answered"), "onepiecemod.offrande.commande": ("C'est fait.", "Done."),
    "entity.onepiecemod.homme_pegase": ("Homme pégase", "Pegasus Man"), "item.onepiecemod.homme_pegase_spawn_egg": ("Œuf : homme pégase", "Pegasus Man Spawn Egg"), "entity.onepiecemod.feu_pegase": ("Feu vert", "Green Fire"),
    "item.onepiecemod.lame_pegase": ("Lame du pégase", "Pegasus Blade"), "onepiecemod.lame_pegase.tooltip": ("Clic droit au sol : un grand bond, puis tu planes", "Right-click on the ground: a great leap, then glide"),
    "onepiecemod.lame_pegase.tooltip2": ("Clic droit en l'air : un éventail de plumes tranchantes", "Right-click in the air: a fan of razor feathers"),
    "onepiecemod.parvis.attend": ("Un brasero mort. Quatre flammes rappelleraient le vaincu… (%s sur %s) Briquet, torche ou flèche enflammée.", "A dead brazier. Four flames would call the vanquished back… (%s of %s) Flint and steel, torch or flaming arrow."),
    "onepiecemod.parvis.allume": ("Le brasero prend… en vert ! %s sur %s", "The brazier catches… in green! %s of %s"), "onepiecemod.parvis.dort": ("La flamme refuse de prendre. Le vent est tombé, il faudra revenir demain.", "The flame will not catch. The wind has died, come back tomorrow."),
    "onepiecemod.parvis.paisible": ("La flamme refuse de prendre : le monde est en paisible.", "The flame will not catch: the world is set to Peaceful."),
    "onepiecemod.parvis.appelle": ("Le vent se lève", "The Wind Rises"), "onepiecemod.parvis.appelle.sub": ("Quatre feux verts brûlent sur le parvis…", "Four green fires burn on the terrace…"),
    "onepiecemod.parvis.vient": ("L'homme pégase", "The Pegasus Man"), "onepiecemod.parvis.vient.sub": ("Celui que le feu vert a vaincu", "The one the green fire defeated"),
    "onepiecemod.parvis.hybride": ("Forme hybride", "Hybrid Form"), "onepiecemod.parvis.hybride.sub": ("Ses ailes noires se déploient", "His dark wings unfold"),
    "onepiecemod.parvis.complet": ("Forme complète", "Full Form"), "onepiecemod.parvis.complet.sub": ("Le pégase du feu vert prend son envol", "The Pegasus of the green fire takes flight"),
    "onepiecemod.parvis.vaincu": ("Le feu vert s'éteint", "The Green Fire Dies"), "onepiecemod.parvis.vaincu.sub": ("Le pégase est redevenu blanc, il est enfin libre", "The Pegasus is white again, and free at last"), "onepiecemod.parvis.commande": ("C'est fait.", "Done."),
    "title.onepiecemod.ely_parvis": ("Parvis du Vent", "Terrace of the Wind"), "title.onepiecemod.ely_parvis.sub": ("Quatre mosaïques, quatre braseros, une défaite", "Four mosaics, four braziers, one defeat")}
from pathlib import Path
VILLE = {b["name"] for b in json.load(open(RES+"onepiece_ville.json"))}
for i, l in enumerate(("fr_fr", "en_us")):
    p = Path(A+f"lang/{l}.json"); s = p.read_text(encoding="utf-8"); d = json.loads(s); d.update({k: v[i] for k, v in T.items()})
    for n, (f, g) in dict(brasero_eteint=("Brasero antique", "Ancient Brazier"), grand_brasero_eteint=("Grand brasero antique", "Great Ancient Brazier"), torchere_eteinte=("Torchère antique", "Ancient Wall Torch"), torche_eteinte=("Torche antique", "Ancient Torch"), vasque_eteinte=("Vasque antique", "Ancient Fire Bowl"),
            vasque_pendue_eteinte=("Vasque pendue antique", "Ancient Hanging Bowl"), foyer_eteint=("Foyer antique", "Ancient Hearth"), lampe_huile=("Lampe à huile antique", "Ancient Oil Lamp"), perle_sibylle=("Perle de la Sibylle", "Sibyl's Pearl"), trepied_sibylle=("Trépied de la Sibylle", "Sibyl's Tripod"), autel_sibylle=("Autel de la Sibylle", "Sibyl's Altar"), brasero_vent=("Brasero du vent", "Brazier of the Wind")).items(): d["block.onepiecemod."+n] = (f, g)[i]
    p.write_text("{\n"+",\n".join(f"  {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}" for k, v in d.items())+"\n}\n", encoding="utf-8")
print(len(FRUITS), "fruits au butin ;", len(T), "textes")
