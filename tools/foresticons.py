"""Le fruit de la foret : texture de l'objet (16 x 16) et icones des techniques (20 x 20)."""
from PIL import Image, ImageDraw, ImageFilter

OUT = "src/main/resources/assets/onepiecemod/textures/"
EDGE = (14, 26, 12, 255)
GREEN = (74, 150, 60, 255)
GREEN_L = (132, 200, 96, 255)
GREEN_D = (40, 96, 40, 255)
BARK = (110, 76, 42, 255)
BARK_L = (150, 108, 64, 255)
BARK_D = (72, 48, 26, 255)
ROOT = (126, 58, 50, 255)
ROOT_D = (84, 36, 34, 255)
SKY = (196, 226, 255, 255)
SKIN = (240, 190, 140, 255)


def outline(img, color=EDGE):
    grown = img.getchannel("A").filter(ImageFilter.MaxFilter(3))
    edge = Image.new("RGBA", img.size, color)
    edge.putalpha(grown)
    return Image.alpha_composite(edge, img)


def fruit():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((2, 4, 13, 15), fill=GREEN)
    d.ellipse((3, 5, 8, 9), fill=GREEN_L)
    d.line([(5, 15), (6, 11), (9, 9), (11, 6)], fill=BARK)
    d.line([(8, 13), (8, 10)], fill=BARK_D)
    d.rectangle((10, 11, 11, 12), fill=GREEN_D)
    d.rectangle((7, 1, 8, 4), fill=BARK_D)
    d.polygon([(8, 2), (12, 0), (13, 2), (9, 4)], fill=GREEN_L)
    outline(img).save(OUT + "item/mori_mori_fruit.png")


def layer():
    return Image.new("RGBA", (20, 20), (0, 0, 0, 0))


def save(img, name):
    outline(img).save(OUT + "gui/skill/" + name + ".png")


def tree(d, x, y, w=6, h=6, trunk=4):
    d.rectangle((x + w // 2 - 1, y + h, x + w // 2, y + h + trunk), fill=BARK)
    d.ellipse((x, y, x + w, y + h), fill=GREEN)
    d.ellipse((x + 1, y + 1, x + w // 2, y + h // 2), fill=GREEN_L)


def roots():
    i = layer(); d = ImageDraw.Draw(i)
    d.rectangle((0, 9, 4, 12), fill=SKIN)
    d.line([(4, 10), (10, 7), (15, 9), (19, 6)], fill=ROOT, width=2)
    d.line([(4, 11), (9, 14), (14, 12), (19, 15)], fill=ROOT_D, width=2)
    d.rectangle((17, 8, 19, 12), fill=GREEN)
    save(i, "forest_roots")


def bind():
    i = layer(); d = ImageDraw.Draw(i)
    d.rectangle((8, 3, 11, 7), fill=SKIN); d.rectangle((7, 7, 12, 14), fill=(60, 80, 160, 255))
    for x in (2, 6, 10, 14):
        d.line([(x, 19), (x + 1, 12), (x + 3, 8)], fill=ROOT, width=2)
    d.line([(1, 16), (19, 16)], fill=BARK_D)
    save(i, "forest_bind")


def giant():
    i = layer(); d = ImageDraw.Draw(i)
    d.rectangle((8, 11, 12, 19), fill=BARK)
    d.rectangle((8, 11, 9, 19), fill=BARK_L)
    d.ellipse((1, 0, 18, 13), fill=GREEN)
    d.ellipse((3, 1, 10, 7), fill=GREEN_L)
    d.ellipse((11, 6, 16, 11), fill=GREEN_D)
    save(i, "forest_tree")


def oaks():
    i = layer(); d = ImageDraw.Draw(i)
    for y in (3, 10, 16): d.line([(0, y), (4, y)], fill=SKY)
    for x, y in ((5, 1), (8, 8), (4, 13)):
        d.rectangle((x, y + 2, x + 5, y + 3), fill=BARK)
        d.ellipse((x + 5, y, x + 11, y + 5), fill=GREEN)
        d.ellipse((x + 6, y + 1, x + 8, y + 2), fill=GREEN_L)
    save(i, "forest_oaks")


def sky():
    i = layer(); d = ImageDraw.Draw(i)
    d.ellipse((1, 0, 18, 8), fill=GREEN)
    d.ellipse((3, 1, 9, 4), fill=GREEN_L)
    d.rectangle((8, 8, 11, 14), fill=BARK)
    d.polygon([(7, 14), (12, 14), (9, 19), (10, 19)], fill=BARK_D)
    d.line([(15, 10), (17, 14)], fill=SKY); d.line([(3, 10), (2, 14)], fill=SKY)
    save(i, "forest_sky")


def vine():
    i = layer(); d = ImageDraw.Draw(i)
    d.rectangle((0, 14, 4, 18), fill=SKIN)
    d.line([(4, 15), (8, 9), (12, 11), (16, 5)], fill=GREEN_D, width=2)
    d.line([(4, 16), (9, 10), (13, 12), (17, 6)], fill=GREEN, width=1)
    d.ellipse((14, 1, 19, 6), fill=GREEN); d.ellipse((15, 2, 17, 3), fill=GREEN_L)
    d.ellipse((7, 7, 10, 9), fill=GREEN_L); d.ellipse((11, 12, 14, 14), fill=GREEN_L)
    save(i, "forest_vine")


def leaves():
    i = layer(); d = ImageDraw.Draw(i)
    for (x, y, c) in ((2, 3, GREEN), (11, 1, GREEN_L), (14, 8, GREEN), (6, 8, GREEN_D), (1, 13, GREEN_L), (10, 14, GREEN), (16, 16, GREEN_D)):
        d.polygon([(x, y + 2), (x + 3, y), (x + 5, y + 3), (x + 2, y + 5)], fill=c)
        d.line([(x + 1, y + 4), (x + 4, y + 1)], fill=GREEN_D)
    d.arc((2, 2, 17, 17), 200, 340, fill=SKY)
    save(i, "forest_leaves")


def seed():
    i = layer(); d = ImageDraw.Draw(i)
    d.rectangle((7, 14, 12, 19), fill=BARK_D)
    d.rectangle((9, 8, 10, 14), fill=BARK)
    d.ellipse((5, 2, 14, 9), fill=GREEN); d.ellipse((6, 3, 9, 5), fill=GREEN_L)
    d.ellipse((1, 11, 5, 15), fill=BARK_L); d.ellipse((14, 12, 18, 16), fill=BARK_L)
    d.line([(1, 17), (18, 17)], fill=BARK_D)
    save(i, "forest_seed")


def grove():
    i = layer(); d = ImageDraw.Draw(i)
    d.ellipse((1, 10, 18, 18), outline=GREEN_L, width=1)
    for x in (3, 8, 13):
        d.rectangle((x + 1, 7, x + 2, 12), fill=BARK)
        d.ellipse((x - 1, 3, x + 4, 8), fill=GREEN); d.ellipse((x, 4, x + 1, 5), fill=GREEN_L)
    d.rectangle((9, 0, 10, 2), fill=(255, 90, 110, 255)); d.rectangle((8, 1, 11, 1), fill=(255, 90, 110, 255))
    save(i, "forest_grove")


if __name__ == "__main__":
    fruit(); roots(); bind(); giant(); oaks(); sky(); vine(); leaves(); seed(); grove()
