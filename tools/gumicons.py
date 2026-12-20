"""Le fruit de caoutchouc : texture de l'objet (16 x 16) et icones des techniques (20 x 20)."""
import math

from PIL import Image, ImageDraw, ImageFilter

OUT = "src/main/resources/assets/onepiecemod/textures/"
EDGE = (30, 14, 24, 255)
PINK = (232, 92, 140, 255)
PINK_L = (250, 150, 186, 255)
PINK_D = (176, 52, 100, 255)
SKIN = (240, 190, 140, 255)
SKIN_D = (206, 150, 100, 255)
RED = (214, 52, 52, 255)
WHITE = (246, 246, 252, 255)
SKY = (196, 226, 255, 255)
GOLD = (250, 214, 80, 255)
DUST = (200, 188, 170, 255)


def outline(img, color=EDGE):
    grown = img.getchannel("A").filter(ImageFilter.MaxFilter(3))
    edge = Image.new("RGBA", img.size, color)
    edge.putalpha(grown)
    return Image.alpha_composite(edge, img)


def fruit():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((2, 4, 13, 15), fill=PINK)
    d.ellipse((3, 5, 8, 9), fill=PINK_L)
    # des spirales
    for r, a0 in ((3, 20), (5, 200)):
        d.arc((8 - r, 10 - r, 8 + r, 10 + r), a0, a0 + 220, fill=PINK_D)
    d.rectangle((7, 1, 8, 4), fill=(70, 120, 48, 255))
    d.polygon([(8, 2), (12, 0), (13, 2), (9, 4)], fill=(96, 158, 62, 255))
    outline(img).save(OUT + "item/gomu_gomu_fruit.png")


def layer():
    return Image.new("RGBA", (20, 20), (0, 0, 0, 0))


def fist(d, x, y, s=4):
    d.rectangle((x, y, x + s, y + s), fill=SKIN)
    d.rectangle((x, y + s - 1, x + s, y + s), fill=SKIN_D)


def arm(d, x0, y0, x1, y1, w=2):
    d.line([(x0, y0), (x1, y1)], fill=SKIN, width=w)


def save(img, name):
    outline(img).save(OUT + "gui/skill/" + name + ".png")


def pistol():
    i = layer(); d = ImageDraw.Draw(i)
    arm(d, 0, 10, 14, 10, 3); fist(d, 14, 8, 4)
    for y in (4, 16): d.line([(3, y), (10, y)], fill=SKY, width=1)
    save(i, "gum_pistol")


def rocket():
    i = layer(); d = ImageDraw.Draw(i)
    arm(d, 1, 3, 9, 10, 2); arm(d, 1, 17, 9, 11, 2)
    d.ellipse((8, 7, 15, 14), fill=PINK_L)
    d.polygon([(12, 5), (19, 10), (12, 15)], fill=RED)
    save(i, "gum_rocket")


def gatling():
    i = layer(); d = ImageDraw.Draw(i)
    for k, (x, y) in enumerate(((2, 2), (9, 5), (5, 11), (12, 12))):
        fist(d, x, y, 4)
        d.line([(x + 6, y + 1), (x + 8, y + 1)], fill=SKY)
    save(i, "gum_gatling")


def whip():
    i = layer(); d = ImageDraw.Draw(i)
    d.arc((-4, 0, 18, 22), 280, 80, fill=SKIN, width=3)
    d.rectangle((14, 14, 18, 17), fill=RED)
    d.line([(2, 3), (8, 1)], fill=SKY); d.line([(2, 17), (8, 19)], fill=SKY)
    save(i, "gum_whip")


def tornado():
    i = layer(); d = ImageDraw.Draw(i)
    for k in range(2):
        pts = [(10 + (3 + 7 * t) * math.cos(k * math.pi + t * 5), 10 + (3 + 7 * t) * math.sin(k * math.pi + t * 5)) for t in [j / 20 for j in range(21)]]
        d.line(pts, fill=SKIN, width=3)
        fist(d, int(pts[-1][0]) - 2, int(pts[-1][1]) - 2, 3)
    d.ellipse((8, 8, 12, 12), fill=RED)
    save(i, "gum_tornado")


def gear():
    i = layer(); d = ImageDraw.Draw(i)
    d.ellipse((4, 6, 16, 18), fill=PINK_L)
    for x, y in ((2, 2), (8, 0), (14, 2)):
        d.ellipse((x, y, x + 4, y + 4), fill=WHITE)
    d.rectangle((7, 10, 8, 12), fill=EDGE); d.rectangle((11, 10, 12, 12), fill=EDGE)
    save(i, "gum_gear")


def catapult():
    i = layer(); d = ImageDraw.Draw(i)
    arm(d, 17, 10, 6, 10, 3); fist(d, 2, 8, 4)
    d.polygon([(11, 3), (11, 6), (4, 4)], fill=RED)
    d.line([(8, 15), (18, 15)], fill=SKY); d.line([(4, 17), (14, 17)], fill=SKY)
    save(i, "gum_catapult")


def ram():
    i = layer(); d = ImageDraw.Draw(i)
    d.ellipse((9, 4, 18, 13), fill=SKIN); d.rectangle((9, 5, 18, 7), fill=(40, 30, 30, 255))
    for y in (6, 10, 14): d.line([(0, y), (8, y)], fill=SKY)
    d.line([(15, 14), (18, 18)], fill=PINK_D, width=2)
    save(i, "gum_ram")


def saw():
    i = layer(); d = ImageDraw.Draw(i)
    arm(d, 0, 10, 8, 10, 2); arm(d, 12, 10, 19, 10, 2)
    fist(d, 0, 8, 3); fist(d, 16, 8, 3)
    d.ellipse((7, 7, 13, 13), fill=PINK_L)
    d.arc((3, 3, 17, 17), 30, 150, fill=GOLD, width=2); d.arc((3, 3, 17, 17), 210, 330, fill=GOLD, width=2)
    save(i, "gum_saw")


def clap():
    i = layer(); d = ImageDraw.Draw(i)
    d.rectangle((0, 7, 7, 14), fill=SKIN); d.rectangle((12, 7, 19, 14), fill=SKIN)
    d.rectangle((0, 12, 7, 14), fill=SKIN_D); d.rectangle((12, 12, 19, 14), fill=SKIN_D)
    for r in (3, 5, 7):
        d.arc((10 - r, 10 - r, 10 + r, 10 + r), 250, 290, fill=WHITE, width=1)
    d.polygon([(9, 1), (11, 1), (10, 5)], fill=GOLD)
    save(i, "gum_clap")


def giant():
    i = layer(); d = ImageDraw.Draw(i)
    d.rectangle((4, 0, 15, 12), fill=SKIN); d.rectangle((4, 9, 15, 12), fill=SKIN_D)
    for x in (6, 9, 12): d.line([(x, 8), (x, 12)], fill=SKIN_D)
    d.polygon([(0, 19), (4, 13), (8, 17), (10, 13), (12, 17), (16, 13), (19, 19)], fill=DUST)
    save(i, "gum_giant")


if __name__ == "__main__":
    fruit(); pistol(); rocket(); gatling(); whip(); tornado(); gear(); catapult(); ram(); saw(); clap(); giant()
