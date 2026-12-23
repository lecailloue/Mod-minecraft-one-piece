"""Fruit du pterosaure : la texture de l'objet (16 x 16) ; les icones de ses techniques (20 x 20). Usage : python3 tools/pteroicons.py"""
import math
from PIL import Image, ImageDraw, ImageFilter
OUT = "src/main/resources/assets/onepiecemod/textures/"
DARK = [(112, 100, 116), (84, 74, 88), (62, 54, 66), (46, 40, 50)]; SKIN = [(196, 150, 214), (166, 116, 190), (134, 88, 160), (104, 66, 128)]
F = {"r": (206, 62, 20), "o": (244, 124, 28), "p": (255, 188, 60), "y": (255, 240, 150)}
im = Image.new("RGBA", (16, 16)); cx, cy = 7.5, 9.2
for y in range(16):
    for x in range(16):
        dx, dy = x-cx, y-cy; d = math.hypot(dx, dy*1.04)
        if d > 5.6: continue
        # une spirale : le cuir sombre, et la peau violette des ailes
        band = (math.atan2(dy, dx)/(2*math.pi)*3+d*.30) % 1; k = min(3, max(0, int(1.6+(dx+dy*1.3)/9*1.9)))
        im.putpixel((x, y), (DARK[k] if band < .56 else SKIN[k])+(255,))
# la tige est une flamme de braise
for y, row in enumerate([".......o........", "......op..r.....", ".....opyo.o.....", "......pyypo.....", ".......oyo......"]):
    for x, q in enumerate(row):
        if q in F: im.putpixel((x, y), F[q]+(255,))
base = Image.new("RGBA", (16, 16), (24, 18, 28, 255)); base.putalpha(im.getchannel("A").filter(ImageFilter.MaxFilter(3))); Image.alpha_composite(base, im).save(OUT+"item/ptero_ptero_fruit.png")
# les icones (20 x 20) : des aplats dessines quinze fois plus grand, puis reduits
A, B, C = (72, 62, 78), (112, 98, 118), (160, 146, 166); V, W = (150, 92, 178), (204, 152, 224); EYE = (214, 246, 255); RED = (186, 48, 40)
def icon(name, shapes):
    im = Image.new("RGBA", (300, 300)); d = ImageDraw.Draw(im)
    for col, *pts in shapes:
        q = [(x*15, y*15) for x, y in pts]
        if len(q) == 1: d.ellipse([q[0][0]-13, q[0][1]-13, q[0][0]+13, q[0][1]+13], fill=col+(255,))
        else: d.polygon(q, fill=col+(255,))
    im = im.resize((20, 20), Image.BOX); a = im.getchannel("A").point(lambda v: 255 if v > 120 else 0)
    px = im.load()
    for y in range(20):
        for x in range(20):
            r, g, b, k = px[x, y]
            px[x, y] = (r, g, b, 255) if k > 120 else (0, 0, 0, 0)
    base = Image.new("RGBA", (20, 20), (24, 18, 28, 255)); base.putalpha(a.filter(ImageFilter.MaxFilter(3))); Image.alpha_composite(base, im).save(OUT+"gui/skill/"+name+".png")
def both(shapes): return [t for col, *pts in shapes for t in ((col, *pts), (col, *[(20-x, y) for x, y in pts]))]
# la forme : de face, les ailes ouvertes, la crete dressee et des braises sur le dos
icon("ptero_form", both([(F["o"], (12, 6), (13, 1), (14.4, 4.4), (15.6, .8), (17, 4)), (F["y"], (12.6, 6), (13.2, 3), (14.4, 5), (15.4, 2.6), (16, 5)),
    (V, (10, 9), (13.6, 5), (19, 4), (19, 10), (17.4, 9.4), (16.4, 13), (14.6, 11.6), (13, 15.4), (11, 13)), (W, (13.8, 6.6), (17.4, 5.8), (17, 8.6), (15.4, 10), (14.4, 8.6)),
    (A, (10, 8), (13.6, 4), (19.2, 3), (19, 5), (13.8, 6.2), (11, 10.4)), (A, (13.2, 5), (14.6, 5), (14.2, 12), (13.2, 12.4)), (A, (10, 9), (12.4, 11), (12, 15), (13, 18.6), (10.6, 18.6), (10, 16))])
    + both([(B, (10, 1), (11, 5), (12.4, 7.6), (11.6, 10.4), (10, 16)), (C, (10, 1.6), (10.6, 6), (10.4, 8))]) + both([(EYE, (11.6, 8.4))]))
# la rafale : le bec ouvert, le jet qui s'elargit
icon("ptero_breath", [(F["r"], (6.6, 10), (12, 5), (14, 5.4), (17, 2.6), (17.4, 5.4), (19.2, 6), (18.4, 9), (19.4, 11), (18, 13), (19, 16), (16, 15.6), (14, 17.4), (12.4, 14.6)),
    (F["o"], (6.6, 10), (12, 6.4), (16.6, 5), (17.6, 9.6), (17, 14), (13, 13.8)), (F["p"], (7, 10), (12, 7.8), (15.8, 7), (16.6, 10), (15.8, 13), (12, 12.4)), (F["y"], (7.6, 10), (12, 8.8), (15, 8.6), (15.4, 10), (14.6, 11.4), (12, 11.2)),
    (B, (.6, 1), (4, 4.4), (6.6, 6.4), (10.4, 8.2), (6, 8.8), (3.4, 9.4), (1.6, 8), (2, 5)), (A, (1.4, 8.6), (4, 9.6), (9.6, 12.8), (4.6, 12.6), (1, 15), (.6, 11)), (RED, (3.4, 9.2), (6, 9), (7.8, 11), (5, 10.6)), (C, (1.4, 2.4), (4, 5.4), (3, 5.6)), (EYE, (4.4, 7))])
# le pique : il fond en diagonale, une trainee de feu derriere lui
icon("ptero_dive", [(F["r"], (1, 1), (5, 2), (4.6, .4), (8, 2.6), (10, 7), (7, 10), (2.6, 8), (.6, 4.6), (2, 5)), (F["o"], (2, 2), (6, 3), (9.6, 7), (7, 9.6), (3, 6.4)), (F["y"], (3.6, 3.6), (6.6, 5), (9, 8), (8, 9), (5, 6.8)),
    (V, (8, 8), (12, 2), (17.6, 1), (15.6, 5), (16.4, 7), (13.6, 8), (12.6, 11)), (V, (8, 8), (2, 12), (1, 17.6), (5, 15.6), (7, 16.4), (8, 13.6), (11, 12.6)), (W, (12.4, 4), (15.4, 2.6), (13.6, 5.8)), (W, (4, 12.4), (2.6, 15.4), (5.8, 13.6)),
    (A, (8, 7), (11.6, 1.6), (17.8, .6), (12.8, 3.4), (10.4, 9)), (A, (7, 8), (1.6, 11.6), (.6, 17.8), (3.4, 12.8), (9, 10.4)), (B, (7, 7), (10, 7.4), (13.6, 11), (13.4, 13.4), (11, 13.6), (7.4, 10)),
    (B, (15, 7.4), (15.4, 11), (15, 13), (19, 19), (13, 15), (11, 15.4), (12, 12)), (C, (15, 8.6), (14.8, 11.4), (13.6, 12)), (EYE, (13.8, 13.6))])
