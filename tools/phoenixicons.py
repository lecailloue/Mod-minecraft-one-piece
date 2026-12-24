"""Icones (20 x 20) des attaques du phoenix : turquoise et or, comme lui."""
import math

from PIL import Image, ImageDraw, ImageFilter

OUT = "src/main/resources/assets/onepiecemod/textures/gui/skill/"
EDGE = (8, 26, 44, 255)
NAVY, TEAL, CYAN, PALE = (20, 86, 124, 255), (38, 146, 180, 255), (84, 206, 214, 255), (200, 248, 244, 255)
BROWN, ORANGE, GOLD, CREAM = (150, 78, 12, 255), (236, 142, 22, 255), (252, 196, 66, 255), (255, 240, 176, 255)


def layer():
    return Image.new("RGBA", (20, 20), (0, 0, 0, 0))


def save(img, name):
    grown = img.getchannel("A").filter(ImageFilter.MaxFilter(3))
    edge = Image.new("RGBA", img.size, EDGE)
    edge.putalpha(grown)
    Image.alpha_composite(edge, img).save(OUT + name + ".png")


def feather(d, x, y, a, size=11):
    """une plume : barbes en losange, axe d'or, pointe vers l'angle a"""
    u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    at = lambda p, q: (x + u[0] * p + v[0] * q, y + u[1] * p + v[1] * q)
    d.polygon([at(-size * .35, 0), at(0, 2.6), at(size * .4, 2.3), at(size * .7, 0), at(size * .4, -2.3), at(0, -2.6)], fill=TEAL)
    d.polygon([at(-size * .35, 0), at(0, 2.6), at(size * .4, 2.3), at(size * .7, 0)], fill=CYAN)
    d.line([at(-size * .7, 0), at(size * .55, 0)], fill=GOLD)


def flame(d, x, y, w, h, dark, mid, light):
    d.polygon([(x - w / 2, y), (x - w * .55, y - h * .4), (x - w * .1, y - h), (x + w * .15, y - h * .62), (x + w * .5, y - h * .75), (x + w / 2, y)], fill=dark)
    d.polygon([(x - w * .32, y), (x - w * .3, y - h * .32), (x - w * .05, y - h * .72), (x + w * .3, y - h * .4), (x + w * .32, y)], fill=mid)
    d.rectangle((x - 1, y - h * .28, x + 1, y), fill=light)


def feathers():
    i = layer(); d = ImageDraw.Draw(i)
    for x, y, a in ((7, 5, -.35), (9, 10, 0), (7, 15, .35)):
        d.line([(1, y + (1 if a < 0 else -1 if a > 0 else 0)), (4, y)], fill=ORANGE)
        feather(d, x + 2, y, a)
    save(i, "phoenix_feathers")


def dive():
    i = layer(); d = ImageDraw.Draw(i)
    for k, c in ((0, NAVY), (1, TEAL), (2, CYAN)): d.polygon([(2 + k, 1 + k), (9 - k, 3), (15 - k, 10 - k), (16 - k, 16 - k), (10 - k, 15 - k), (3, 9 - k)], fill=c)
    d.polygon([(18, 18), (9, 15), (12, 12), (15, 9)], fill=ORANGE); d.polygon([(18, 18), (12, 15), (15, 12)], fill=GOLD); d.point([(16, 16), (17, 17)], fill=CREAM)
    d.line([(1, 8), (4, 11)], fill=GOLD); d.line([(8, 1), (11, 4)], fill=GOLD)
    save(i, "phoenix_dive")


def chains():
    i = layer(); d = ImageDraw.Draw(i)
    for x, y in ((3, 16), (6, 13), (16, 16), (13, 13)): d.ellipse((x - 2, y - 2, x + 2, y + 2), outline=GOLD); d.point([(x - 1, y - 2)], fill=CREAM); d.point([(x + 1, y + 2)], fill=BROWN)
    d.ellipse((5, 3, 14, 11), outline=ORANGE, width=2); d.arc((5, 3, 14, 11), 180, 300, fill=CREAM)
    flame(d, 10, 11, 6, 9, TEAL, CYAN, PALE)
    save(i, "phoenix_chains")


def twister():
    i = layer(); d = ImageDraw.Draw(i)
    for k, (y, w) in enumerate(((3, 8.5), (6, 7), (9, 5.5), (12, 4), (15, 2.8), (17, 1.6))):
        x = 10 + (1, -1, 1, 0, 1, 0)[k]; d.ellipse((x - w, y - 1.6, x + w, y + 1.6), fill=(CYAN, TEAL)[k % 2]); d.arc((x - w, y - 1.6, x + w, y + 1.6), 20, 160, fill=(GOLD, ORANGE)[k % 2])
    d.ellipse((5, 2, 15, 4), fill=NAVY)
    save(i, "phoenix_twister")


def life():
    i = layer(); d = ImageDraw.Draw(i)
    d.ellipse((1, 12, 18, 18), outline=TEAL, width=2); d.arc((1, 12, 18, 18), 180, 360, fill=CYAN)
    flame(d, 3.5, 15, 4, 8, TEAL, CYAN, PALE); flame(d, 16, 15, 4, 8, TEAL, CYAN, PALE)
    d.ellipse((5, 3, 10, 8), fill=GOLD); d.ellipse((9, 3, 14, 8), fill=GOLD); d.polygon([(5, 6), (14, 6), (9.5, 12)], fill=GOLD); d.rectangle((6, 4, 7, 5), fill=CREAM); d.line([(9, 11), (13, 7)], fill=ORANGE)
    save(i, "phoenix_life")


def rebirth():
    i = layer(); d = ImageDraw.Draw(i)
    flame(d, 4, 17, 6, 10, BROWN, ORANGE, GOLD); flame(d, 16, 17, 6, 10, BROWN, ORANGE, GOLD)
    d.ellipse((4, 2, 15, 17), fill=TEAL); d.ellipse((5, 3, 12, 13), fill=CYAN); d.ellipse((6, 4, 9, 8), fill=PALE)
    d.line([(9, 2), (11, 6), (8, 9), (12, 12), (9, 16)], fill=CREAM); d.line([(10, 2), (12, 6), (9, 9), (13, 12), (10, 16)], fill=ORANGE)
    save(i, "phoenix_rebirth")


for draw in (feathers, dive, chains, twister, life, rebirth): draw()
