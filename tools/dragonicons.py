"""Fruit du dragon : la texture de l'objet (16 x 16) et les icones de ses techniques (20 x 20). Usage : python3 tools/dragonicons.py"""
import json, math
from PIL import Image, ImageFilter
RES = "src/main/resources/assets/onepiecemod/"; OUT = RES+"textures/"
C = {".": None, "a": (16, 48, 108), "b": (28, 88, 172), "c": (44, 132, 220), "d": (92, 184, 244), "e": (178, 230, 255), "w": (250, 253, 255),
     "g": (132, 84, 28), "h": (206, 146, 48), "i": (246, 206, 104), "r": (206, 52, 24), "o": (244, 118, 28), "p": (255, 180, 56), "y": (255, 236, 140),
     "k": (30, 34, 52), "l": (58, 64, 92), "m": (96, 104, 138), "n": (148, 158, 190), "u": (120, 200, 250)}
def draw(rows, path, edge=(12, 18, 40, 255)):
    w, h = max(map(len, rows)), len(rows); im = Image.new("RGBA", (w, h))
    for y, r in enumerate(rows):
        for x, q in enumerate(r):
            if C[q]: im.putpixel((x, y), C[q]+(255,))
    base = Image.new("RGBA", (w, h), edge); base.putalpha(im.getchannel("A").filter(ImageFilter.MaxFilter(3)))
    Image.alpha_composite(base, im).save(OUT+path)
# le fruit : une spirale d'ecailles d'azur, une tige d'or en deux petites cornes
def fruit(path):
    im = Image.new("RGBA", (16, 16)); cx, cy = 7.5, 9
    for y in range(16):
        for x in range(16):
            dx, dy = x-cx, y-cy; d = math.hypot(dx, dy*1.04)
            if d > 5.75: continue
            band = (math.atan2(dy, dx)/(2*math.pi)*3+d*.30) % 1; light = -(dx+dy*1.3)/9
            im.putpixel((x, y), (C["edcb"[min(3, max(0, int(1.5-light*1.8)))]] if band < .5 else C["cbba"[min(3, max(0, int(1.5-light*1.8)))]])+(255,))
    for y, row in enumerate(["...i.......i....", "...hi.....ih....", "....hhi.ihh.....", "......ghg......."]):
        for x, q in enumerate(row):
            if C[q]: im.putpixel((x, y), C[q]+(255,))
    base = Image.new("RGBA", (16, 16), (12, 18, 40, 255)); base.putalpha(im.getchannel("A").filter(ImageFilter.MaxFilter(3))); Image.alpha_composite(base, im).save(OUT+path)
fruit("item/dragon_dragon_fruit.png")
# la forme : une ecaille-bouclier sous deux cornes d'or
draw(["....................",
      ".i................i.",
      ".hi..............ih.",
      ".hhi....i..i....ihh.",
      "..hhii..h..h..iihh..",
      "...ghhhhhiihhhhhg...",
      ".....gghhiihhgg.....",
      ".....dddccccccb.....",
      "....deedcccccbba....",
      "....deddcbbccbba....",
      "....ddccbeebccba....",
      "....dccbeddebcba....",
      "....ccbcdccdcbba....",
      "....ccccbbbbccba....",
      ".....ccccccccba.....",
      ".....bccccccbba.....",
      "......bcccbbba......",
      ".......bbbbaa.......",
      ".........aa.........",
      "...................."], "gui/skill/dragon_form.png")
# le souffle : un jet qui s'elargit
draw(["....................",
      "..............oo....",
      ".............op.o...",
      "...........oopo.....",
      ".........oopppoo.o..",
      "........opppyppo....",
      "......oopyyyyppoo...",
      ".....oppyyyyyyppo.r.",
      "....opyyywwyyyppoo..",
      ".ddopyywwwwwyyypppo.",
      ".cdopyywwwwwyyypppo.",
      "....opyyywwyyyppoo..",
      ".....oppyyyyyyppo.r.",
      "......oopyyyyppoo...",
      "........opppyppo....",
      ".........oopppoo.o..",
      "...........oopo.....",
      ".............op.o...",
      "..............oo....",
      "...................."], "gui/skill/dragon_breath.png")
# le pique : une griffe d'azur qui fend l'air
draw(["....................",
      ".e..................",
      ".de....u............",
      "..dd....u...........",
      "..cdde...uu.........",
      "...cddd....u........",
      "....cdded...uu......",
      ".u...ccddee...u.....",
      "..u...ccdddde.......",
      "...u...cccddddee....",
      "....u...bcccddddde..",
      ".....u...bbcccddddi.",
      "..........bbccccihi.",
      ".......u...bbbcihhi.",
      "........u....bihhi..",
      ".........u...ihhi...",
      "............ihhi....",
      ".............ii.....",
      "....................",
      "...................."], "gui/skill/dragon_dive.png")
# la foudre : un nuage noir et ses eclairs
draw(["....................",
      ".......nnnn.........",
      ".....nnmmmmn..nn....",
      "....nmmmmmmmnnmmn...",
      "..nnmmlllmmmmmmmmn..",
      ".nmmlllllllmmllmmmn.",
      ".mmllllllllllllllmm.",
      ".mllkkkllllkkklllkm.",
      "..kkkkkkkkkkkkkkkk..",
      ".....ww.......ww....",
      "....wwe..w...wwe....",
      "...wwe..wwe.wwwwe...",
      "...wwwweww....wwe...",
      ".....wwewwwe.wwe....",
      "....wwe..wwe.we.....",
      "....we..wwe..e......",
      "...we...we..........",
      "...e...we...........",
      ".......e............",
      "...................."], "gui/skill/dragon_storm.png", (24, 30, 70, 255))
json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": "onepiecemod:item/dragon_dragon_fruit"}}, open(RES+"models/item/dragon_dragon_fruit.json", "w"), indent=2)
# la recette : ce que laisse le boss, et de l'or pour les cornes
json.dump({"type": "minecraft:crafting_shaped", "category": "misc", "pattern": ["CEC", "EAE", "CEC"],
           "key": {"C": {"item": "onepiecemod:azure_scale"}, "E": {"item": "minecraft:gold_ingot"}, "A": {"item": "onepiecemod:storm_heart"}},
           "result": {"id": "onepiecemod:dragon_dragon_fruit", "count": 1}}, open("src/main/resources/data/onepiecemod/recipe/dragon_dragon_fruit.json", "w"), indent=2)
