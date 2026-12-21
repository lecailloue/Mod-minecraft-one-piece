"""Les techniques de Lucci (leopard) : 12 icones de 20 x 20."""
import math

from PIL import Image, ImageDraw, ImageFilter

OUT = "src/main/resources/assets/onepiecemod/textures/gui/skill/"
EDGE = (14, 18, 52, 255)
GOLD = (236, 176, 52, 255)
GOLD_D = (190, 126, 30, 255)
CREAM = (246, 228, 184, 255)
BLACK = (24, 18, 30, 255)
SMOKE = (70, 52, 110, 255)
WHITE = (240, 242, 252, 255)
SKY = (170, 214, 255, 255)
RED = (214, 60, 60, 255)
STEEL = (170, 180, 196, 255)


def outline(img):
    grown = img.getchannel("A").filter(ImageFilter.MaxFilter(3))
    edge = Image.new("RGBA", img.size, EDGE)
    edge.putalpha(grown)
    return Image.alpha_composite(edge, img)


def new():
    img = Image.new("RGBA", (20, 20), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def save(img, name):
    outline(img).save(OUT + name + ".png")


def bite():
    i, d = new()
    d.polygon([(2, 3), (18, 3), (16, 9), (4, 9)], fill=CREAM)
    for x in range(3, 17, 3): d.polygon([(x, 8), (x + 2, 8), (x + 1, 12)], fill=WHITE)
    d.polygon([(2, 17), (18, 17), (16, 11), (4, 11)], fill=CREAM)
    for x in range(4, 16, 3): d.polygon([(x, 12), (x + 2, 12), (x + 1, 9)], fill=WHITE)
    d.rectangle((6, 9, 13, 11), fill=RED)
    save(i, "neko_bite")


def bachi():
    i, d = new()
    d.rectangle((2, 9, 4, 10), fill=SKY); d.rectangle((6, 9, 12, 10), fill=WHITE); d.rectangle((14, 8, 18, 11), fill=GOLD)
    d.line([(0, 6), (8, 6)], fill=SKY); d.line([(0, 14), (8, 14)], fill=SKY)
    d.polygon([(14, 4), (19, 9), (14, 14)], fill=WHITE)
    save(i, "neko_bachi")


def ouren():
    i, d = new()
    for k, y in enumerate((2, 6, 10, 14)):
        d.rectangle((3 + k * 2, y, 13 + k * 2, y + 1), fill=SKY)
        d.rectangle((14 + k * 2, y - 1, 16 + k * 2, y + 2), fill=GOLD)
    save(i, "neko_ouren")


def kamisori():
    i, d = new()
    d.line([(1, 17), (6, 5), (11, 15), (18, 3)], fill=BLACK, width=3)
    d.line([(1, 17), (6, 5), (11, 15), (18, 3)], fill=SMOKE, width=1)
    d.polygon([(16, 1), (19, 4), (17, 6)], fill=WHITE)
    save(i, "neko_kamisori")


def hyoubi():
    i, d = new()
    d.arc((1, 2, 18, 19), 200, 20, fill=WHITE, width=3)
    d.arc((4, 5, 15, 16), 200, 40, fill=SKY, width=2)
    d.rectangle((14, 12, 18, 16), fill=BLACK)
    d.rectangle((1, 6, 3, 9), fill=GOLD)
    save(i, "neko_hyoubi")


def tail():
    i, d = new()
    pts = [(2, 16), (5, 10), (10, 8), (14, 11), (12, 15), (8, 13)]
    d.line(pts, fill=GOLD, width=4)
    for x, y in ((5, 11), (10, 9), (13, 11)): d.rectangle((x, y, x + 1, y + 1), fill=BLACK)
    d.rectangle((6, 12, 10, 14), fill=BLACK)
    d.ellipse((13, 1, 18, 6), fill=STEEL)
    save(i, "neko_tail")


def gaichou():
    i, d = new()
    d.pieslice((-4, 4, 22, 28), 200, 340, fill=WHITE)
    d.pieslice((-4, 8, 22, 28), 200, 340, fill=(0, 0, 0, 0))
    d.arc((0, 0, 19, 22), 210, 330, fill=SKY, width=2)
    d.polygon([(4, 12), (10, 2), (16, 12)], fill=None)
    d.line([(1, 8), (10, 2), (18, 8)], fill=WHITE, width=3)
    d.line([(3, 12), (10, 6), (16, 12)], fill=SKY, width=2)
    save(i, "neko_gaichou")


def tekkai():
    i, d = new()
    d.rectangle((4, 2, 15, 17), fill=STEEL)
    d.rectangle((4, 2, 15, 5), fill=WHITE)
    d.rectangle((9, 6, 10, 15), fill=(120, 130, 150, 255))
    for r in (7, 9):
        d.arc((10 - r, 9 - r, 10 + r, 9 + r), 330, 30, fill=SKY, width=1)
        d.arc((10 - r, 9 - r, 10 + r, 9 + r), 150, 210, fill=SKY, width=1)
    save(i, "neko_tekkai")


def madara():
    i, d = new()
    for k, (x, y) in enumerate(((1, 2), (5, 6), (2, 10), (6, 14), (3, 17))):
        d.rectangle((x, y, x + 7, y + 1), fill=SKY)
        d.rectangle((x + 8, y - 1, x + 11, y + 2), fill=GOLD if k % 2 == 0 else CREAM)
    d.polygon([(15, 3), (19, 9), (15, 15)], fill=GOLD_D)
    save(i, "neko_madara")


def rokuogan():
    i, d = new()
    d.rectangle((1, 7, 6, 12), fill=CREAM); d.rectangle((1, 11, 6, 12), fill=GOLD)
    for r in (3, 6, 9):
        d.arc((11 - r, 10 - r, 11 + r, 10 + r), 0, 360, fill=WHITE if r == 6 else SKY, width=1)
    d.ellipse((9, 8, 13, 12), fill=RED)
    save(i, "neko_rokuogan")


def fluid():
    i, d = new()
    d.polygon([(10, 1), (15, 8), (14, 16), (10, 19), (6, 16), (5, 8)], fill=BLACK)
    d.polygon([(10, 4), (13, 9), (12, 15), (10, 17), (8, 15), (7, 9)], fill=SMOKE)
    d.rectangle((9, 8, 10, 12), fill=WHITE)
    save(i, "neko_fluid")


def saidai():
    i, d = new()
    d.polygon([(1, 9), (7, 4), (7, 15)], fill=CREAM)
    for r, c in ((5, SKY), (8, WHITE), (11, SKY), (14, WHITE)):
        d.arc((7 - r, 10 - r * 1.1, 7 + r, 10 + r * 1.1), 300, 60, fill=c, width=2)
    d.polygon([(15, 14), (19, 19), (12, 19)], fill=(150, 130, 110, 255))
    save(i, "neko_saidai")


for f in (bite, bachi, ouren, kamisori, hyoubi, tail, gaichou, tekkai, madara, rokuogan, fluid, saidai):
    f()
