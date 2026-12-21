"""Le fruit du leopard : texture de l'objet (16 x 16) et icones des techniques (20 x 20)."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

OUT = "src/main/resources/assets/onepiecemod/textures/"
EDGE = (14, 18, 52, 255)
GOLD = (236, 176, 52, 255)
GOLD_D = (190, 126, 30, 255)
CREAM = (246, 228, 184, 255)
BLACK = (24, 18, 30, 255)
SMOKE = (44, 34, 70, 255)
WHITE = (240, 242, 252, 255)


def outline(img, color=EDGE):
    alpha = img.getchannel("A")
    grown = alpha.filter(ImageFilter.MaxFilter(3))
    edge = Image.new("RGBA", img.size, color)
    edge.putalpha(grown)
    return Image.alpha_composite(edge, img)


def fruit():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((2, 4, 13, 15), fill=GOLD)
    d.ellipse((3, 5, 9, 10), fill=(250, 208, 96, 255))
    d.arc((2, 4, 13, 15), 20, 160, fill=GOLD_D)
    for x, y in ((5, 7), (9, 6), (11, 10), (7, 11), (4, 11), (10, 13), (8, 8)):
        d.rectangle((x, y, x + 1, y + 1), fill=BLACK)
    d.rectangle((7, 1, 8, 4), fill=(70, 120, 48, 255))
    d.polygon([(8, 2), (12, 0), (13, 2), (9, 4)], fill=(96, 158, 62, 255))
    outline(img).save(OUT + "item/neko_neko_fruit.png")


def layer():
    return Image.new("RGBA", (20, 20), (0, 0, 0, 0))


def spots(d, pts):
    for x, y in pts:
        d.rectangle((x, y, x + 1, y + 1), fill=BLACK)


def hybrid():
    img = layer(); d = ImageDraw.Draw(img)
    d.rectangle((6, 1, 13, 9), fill=GOLD); d.rectangle((5, 0, 7, 2), fill=GOLD); d.rectangle((12, 0, 14, 2), fill=GOLD)
    d.rectangle((7, 6, 12, 9), fill=CREAM); d.rectangle((9, 6, 10, 7), fill=(94, 54, 54, 255))
    d.rectangle((7, 4, 8, 4), fill=(190, 204, 60, 255)); d.rectangle((11, 4, 12, 4), fill=(190, 204, 60, 255))
    d.rectangle((3, 10, 16, 19), fill=GOLD); d.rectangle((8, 11, 11, 17), fill=CREAM)
    spots(d, [(4, 12), (14, 13), (5, 16), (13, 17), (7, 2)])
    outline(img).save(OUT + "gui/skill/neko_hybrid.png")


def beast():
    img = layer(); d = ImageDraw.Draw(img)
    d.ellipse((5, 10, 14, 19), fill=GOLD)
    for x, y in ((2, 6), (7, 2), (12, 2), (16, 6)):
        d.ellipse((x, y, x + 3, y + 4), fill=GOLD)
    d.ellipse((7, 12, 12, 17), fill=CREAM)
    spots(d, [(3, 7), (13, 3), (6, 11)])
    outline(img).save(OUT + "gui/skill/neko_beast.png")


def awake():
    img = layer(); d = ImageDraw.Draw(img)
    random.seed(3)
    for k in range(3):
        pts = []
        for i in range(26):
            t = i / 25.0
            a = k * 2.1 + t * 5.0
            r = 9 - t * 6
            pts.append((10 + r * math.cos(a), 10 + r * math.sin(a)))
        d.line(pts, fill=SMOKE, width=2)
    d.ellipse((6, 5, 14, 14), fill=GOLD)
    d.rectangle((7, 8, 9, 9), fill=WHITE); d.rectangle((11, 8, 13, 9), fill=WHITE)
    spots(d, [(7, 6), (12, 11)])
    outline(img).save(OUT + "gui/skill/neko_awake.png")










if __name__ == "__main__":
    fruit(); hybrid(); beast(); awake(); 
