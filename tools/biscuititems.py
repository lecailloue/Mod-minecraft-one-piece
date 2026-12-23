"""Butins du golem croustillant (32 x 32) et icones de ses invocations (20 x 20). Usage : python3 tools/biscuititems.py"""
import json, math
from PIL import Image, ImageFilter
RES = "src/main/resources/assets/onepiecemod/"; OUT = (38, 20, 12, 255)
def ramp(c, k): k = max(0, min(.9999, k))*(len(c)-1); i = int(k); return tuple(int(a+(b-a)*(k-i)) for a, b in zip(c[i], c[i+1]))+(255,)
def rim(im): base = Image.new("RGBA", im.size, OUT); base.putalpha(im.getchannel("A").filter(ImageFilter.MaxFilter(3))); return Image.alpha_composite(base, im)
CRUST = [(122, 66, 24), (178, 106, 40), (222, 154, 66), (244, 196, 106), (255, 226, 150)]
def fragment():
    im = Image.new("RGBA", (32, 32)); p = im.load()
    def chip(cx, cy, w, h, turn, holes=()):
        for y in range(32):
            for x in range(32):
                a, b = x-cx, y-cy; u, v = a*math.cos(turn)+b*math.sin(turn), -a*math.sin(turn)+b*math.cos(turn)
                bite = 1.3*math.sin(u*1.3+cx)+.9*math.sin(v*1.7)
                if abs(u) > w+(bite if u > 0 else 0) or abs(v) > h+(bite*.6 if v < 0 else 0): continue
                k = .62-.05*(u/w*4)-.22*v/h+.06*math.sin(x*2.1+y*3.3); k -= .35 if v > h-1.6 else 0
                if any(math.hypot(u-q, v-r) < .95 for q, r in holes): k = .02
                p[x, y] = ramp(CRUST, k)
    chip(15, 14, 11, 6.2, -.75, ((-6, -1), (-1, -2), (4, -1), (-3, 2.4), (2, 2.6), (7, 1.6))); chip(24.5, 25, 2.4, 1.8, -.3); chip(28, 20.5, 1.3, 1.1, .4)
    return rim(im)
def blade():
    im = Image.new("RGBA", (32, 32)); p = im.load(); STEEL = [(84, 92, 116), (138, 148, 172), (192, 200, 218), (232, 238, 248), (255, 255, 255)]
    for y in range(32):
        for x in range(32):
            u, v = ((x-3)-(y-28))/math.sqrt(2), ((x-3)+(y-28))/math.sqrt(2)  # u : du pommeau vers la pointe
            if 14 < u < 35.5 and abs(v) < min(2.9, (35.5-u)*.75): p[x, y] = ramp(STEEL, .86 if abs(v) < .55 else .62 if v < 0 else .28)
            elif 11 < u <= 14 and abs(v) < 6.4: p[x, y] = ramp(CRUST, .74-.05*abs(v)-(.3 if u < 11.9 else 0)+(.2 if abs(v) < 1 else 0))
            elif 2.2 < u <= 11 and abs(v) < 1.7: p[x, y] = ramp([(70, 20, 30), (128, 34, 48), (166, 54, 62)], .35+.5*(math.sin(u*2.1) > 0)-.12*v)
            elif -1.4 < u <= 2.2 and abs(v) < 2.3: p[x, y] = ramp(CRUST, .6-.1*v)
    return rim(im)
def helmet():
    C = {".": None, "r": (170, 34, 44), "R": (112, 20, 34), "o": (240, 160, 40), "b": (214, 150, 66), "B": (170, 106, 42), "l": (244, 200, 116), "d": (96, 56, 28), "k": (36, 20, 14), "y": (255, 220, 80), "g": (30, 84, 78)}
    rows = ["....................", ".........orrr.......", "........oorrrr......", "........oorrrrR.....", "........ooRrrrR.....", "......dddddddddd....", ".....dllbbbbbbBBd...", ".....dlbkbbbkbbBd...",
            ".....dlbbbbbbbbBd...", ".....dddddddddddd...", ".....dkkkyyyykkkd...", ".....dkyyykkyyykd...", ".....dddkkddkkddd...", ".....dlbdkbbkdbBd...", ".....dlbdkbbkdbBd...", "......dbddbbddBd....", "....ggddddddddddgg..", "...gggrggggggggrggg.", "..ggggrrggggggrrgggg", "...................."]
    im = Image.new("RGBA", (20, 20))
    for y, r in enumerate(rows):
        for x, q in enumerate(r[:20]):
            if C[q]: im.putpixel((x, y), C[q]+(255,))
    return rim(im)
for n, im, hold in (("fragment_croustillant", fragment(), "generated"), ("lame_du_golem", blade(), "handheld")):
    im.save(RES+"textures/item/"+n+".png"); json.dump({"parent": "minecraft:item/"+hold, "textures": {"layer0": "onepiecemod:item/"+n}}, open(RES+"models/item/"+n+".json", "w"), indent=2)
h = helmet(); h.save(RES+"textures/gui/skill/soldier.png")  # un golem ; l'armee : trois, l'un devant les autres
back = Image.eval(h, lambda v: v); px = back.load()
for y in range(20):
    for x in range(20): r, g, b, a = px[x, y]; px[x, y] = (r*6//10, g*6//10, b*7//10, a)
troop = Image.new("RGBA", (20, 20))
for im, x, y in ((back, -6, -2), (back, 6, -2), (h, 0, 2)): troop.alpha_composite(im.crop((max(0, -x), max(0, -y), min(20, 20-x), min(20, 20-y))), (max(0, x), max(0, y)))
troop.save(RES+"textures/gui/skill/army.png")
json.dump({"parent": "minecraft:item/template_spawn_egg"}, open(RES+"models/item/biscuit_golem_spawn_egg.json", "w"), indent=2)
F = {"item": "onepiecemod:fragment_croustillant"}
for n, pat, key in (("casque_croustillant", ["FFF", "F F"], {}), ("plastron_croustillant", ["F F", "FFF", "FFF"], {}), ("jambieres_croustillantes", ["FFF", "F F", "F F"], {}), ("bottes_croustillantes", ["F F", "F F"], {}),
                    ("epee_croustillante", ["F", "F", "S"], {"S": {"item": "minecraft:stick"}}), ("bouclier_biscuit", ["FIF", "FFF", " F "], {"I": {"item": "minecraft:iron_ingot"}})):
    json.dump({"type": "minecraft:crafting_shaped", "category": "equipment", "pattern": pat, "key": {"F": F, **key}, "result": {"id": "onepiecemod:"+n, "count": 1}}, open("src/main/resources/data/onepiecemod/recipe/"+n+".json", "w"), indent=2)
json.dump({"type": "minecraft:entity", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": "onepiecemod:fragment_croustillant", "functions": [{"function": "minecraft:set_count", "count": {"min": 12, "max": 20}}]}]},
           {"rolls": 1, "entries": [{"type": "minecraft:item", "name": "onepiecemod:lame_du_golem"}]}]}, open("src/main/resources/data/onepiecemod/loot_table/entities/biscuit_golem.json", "w"), indent=2)
